# Jungle Relic Quest

A blocky pixel-art math adventure for 4th graders. Explore the jungle as an
archaeologist, dig at the X marks, and answer math questions to unearth 14
ancient relics. Find them all to open the Lost Temple for the final challenge!

## Play

    ./run.sh

(First run creates a virtualenv and installs `pygame-ce`.)

- **Arrow keys + Enter** (or click) – pick your explorer card; **N** – new explorer
- **Left / Right** (title screen) – pick a world; **Enter** – start at the rank you picked last time
- **Arrow keys** – walk
- **Number keys + Enter** (or click the keypad) – answer
- **Comma / Space** – between numbers in a list answer; **X** – the × in a factor pair
- **Y / N**, **P / C / N** (or click) – yes / no and prime / composite / neither questions
- **H** – ask Professor Tuki for a hint
- **Esc** – leave a dig site / back to menu / switch explorer (from the title screen) /
  quit (from "Who's playing?")
- **Q** (title screen) – quit
- **F11** – fullscreen
- **M** – show / hide the treasure map (once you've found it)
- **S** – turn the background sounds (animals, radio beeps, rain, thunder) on/off
- **W** – change the weather
- **T** – skip ahead to the next time of day

## Weather and day / night

The sun rises and sets as you play: a full day and night takes 6 minutes,
with orange sunsets, dark blue nights (dig sites, chests, jack-o'-lanterns
and your lantern glow brighter, and fireflies come out) and pink dawns.
Every minute or two the weather drifts to something new: clear, cloudy,
overcast, fog, rain, or a thunderstorm with lightning and thunder. Autumn
Hollow sometimes gets an early snow; the jungle never does. The Lunar Base
has no clouds or rain at all: it gets dust storms and meteor showers instead.
It's just for
looks: weather and nighttime never slow you down or change the game. The
corner of the screen shows the time of day and weather, and **W** / **T**
let you flip through them yourself.

## Explorers

The game opens on **Who's playing?**: a card for each explorer, 12 to a page
(**<** / **>** for more), so a family or a whole class can share one computer.
Click **+ NEW EXPLORER** to make one: type a name (up to 12 letters), then
pick a picture and a color. Each explorer has their own saved game for each
world, remembers the world and rank they played last, and keeps lifetime stats
that winning doesn't wipe out: relics found, wins, questions answered and how
many were right on the first try, overall and for each topic.

### Grown-ups

**GROWN-UPS** (or **G**) asks for a 4-digit PIN; the first time, you make
one up. Then pick an explorer to see their stats, **rename** them (or change
their picture and color), **lock their rank** to Explorer only or Expert only,
or **delete** them (press DELETE twice). Forgot the PIN? Delete `settings.json`
in the game folder: that resets the PIN (and the sound and fullscreen
settings) and leaves every explorer alone.

## Saving

Your progress saves automatically every time you dig up a relic, open a
treasure chest or find a secret grove, and again when you go back to the menu
or close the window. Next time, pick the same world and press **C** (or click
**CONTINUE**) to pick up where you left off: relics, stars, the treasure map
and where you were standing. Each world keeps its own save, for each explorer.
Explorers live in the `profiles/` folder next to the game, one file each
(`profiles/p-0001.json`...), so one can be copied to another computer or backed
up. Sound on / off, fullscreen and the grown-up PIN live in `settings.json`.
A `save.json` from before explorers existed becomes the explorer
**Player 1** the first time the game runs (the old file is kept as
`save.json.migrated`). Winning a world clears its save so the next game
starts fresh, and starting a new game over an old save only replaces it once
the new game has made some progress.

## Worlds

Pick a world on the title screen with the arrow buttons (or LEFT / RIGHT):

- **The Jungle** – the original: rivers, ruins and the Lost Temple, with
  Professor Tuki the toucan.
- **Autumn Hollow** – an October version with a hint of Halloween. Wander a
  corn maze, pumpkin patches lit by flickering jack-o'-lanterns, a hay-bale
  farm with a scarecrow, and a leaf-strewn creek, while fall leaves drift
  down and bats flap past. Professor Hoot (an owl in a witch's hat) guides you
  to 14 autumn relics (candy corn, a witch's broomstick, a bubbling
  cauldron...) that unlock the Old Hollow Manor, where a friendly ghost
  floats about. Owls, crows, crickets and a far-off wolf call from the woods.
  The hidden hollows hold trick-or-treat pails full of candy.
- **Lunar Base** – a moon landscape of boulders, small craters and boot
  prints, split by a deep moon canyon (a *rille*) that you cross on steel
  gantry bridges. Visit the old gold-foil lander on its landing pad, a solar
  farm, a rover depot and a wide crater floor. Professor Beep, a little rover
  robot, guides you to 14 space relics (a moon rock, an astronaut's helmet, a
  mission flag, a tiny satellite, a mini rocket...) that open the airlock of
  Moon Base Alpha. Radio antennas glow red after dark and Earth hangs in the
  title screen sky. Radio beeps, static and rover hum replace the animal calls.
  The secret groves are **hidden craters**: pools of black crater shadow (with a
  sunlit rim and a few glints of starlight) that part as you walk in, and the
  treasure chests are supply crates.
- **Training Camp** – a summer camp for every sport and none of them: mowed
  fields, a springy red running track, a pond with a wooden dock, and a
  bright grandstand to reach. Weave through a **cone course** on a blue
  training mat, hop a sandy **tire run** (with a water cooler at the start),
  and visit a **bleacher yard** with flagpoles at its corners. Coach Tuck, a
  tortoise in a ball cap, guides you to 14 pieces of gear (a golden whistle, a
  stopwatch, a gold medal, a rainbow practice ball, an agility ladder, a lucky
  number jersey...) that open the gate of the Grand Stadium. The secret groves
  are **secret spots** under big striped tents, the treasure chests are gear
  bags, and confetti bursts out when you find one. Whistles, cheers, a bouncing
  ball and the occasional frog or songbird make the sound. Summer weather
  includes the odd thunderstorm. It uses no team, school or league names,
  colors or mascots, and nothing that belongs to a single sport.
- **Transit City** – a busy, made-up city: blocks of buildings, roads with
  dashed lines, crosswalks and bus stops, a canal with road bridges, and a
  grand old train station (with a clock on its copper roof) to reach. Visit an
  **airport apron** with parked planes and a control tower, a **train yard**
  of platforms and waiting trains, a **bus depot**, and a **subway plaza** with
  subway entrances, bike racks and a taxi stand. Conductor Coo, a pigeon in a
  conductor's cap, guides you to 14 transit treasures (a brass token, a trolley
  bell, a station clock, a signal lantern, pilot wings, a toy locomotive...)
  that open the doors of the Grand Station. The secret groves are **secret
  spots** hidden under highway overpasses, glass station roofs or park trees,
  and the treasure chests are lost suitcases. Car horns, trolley bells, train
  horns, jets, crosswalk beeps and cooing pigeons make the sound. It uses no
  real city, transit agency, airline or station names, logos or maps.

## A new map every game

Every new game draws a brand-new map for its world: the river winds a
different way, the landmarks and clearings move around, trails link them up
(with bridges over the water), and the dig sites, treasure chests and secret
groves land in new spots. Everything is always reachable from camp. A saved
game remembers its map, so **CONTINUE** brings you back to the same one.
(Games saved before maps were random continue on the original hand-drawn map.)

## Secret groves

Each world is 68 × 42 tiles (about 4 × 4 screens), and the view scrolls with you.
Two see-through layers of leaves hang between you and the ground; they slide
past faster than the ground as you walk (the nearer layer fastest), so the
forest feels deep.

Each world also has its special areas: Transit City has an **airport apron**, a
**train yard**, a **bus depot** and a **subway plaza**; the Training Camp has a **cone course**,
a **tire run** and a **bleacher yard**; the Lunar Base has a **landing site**,
a **solar farm**, a **rover depot** and a **crater floor**; the jungle has a reedy **marsh**
with deep pools and a **ruined temple** full of broken pillars and stone idols;
Autumn Hollow has a **corn maze**, a **graveyard** behind an iron fence (with
its own friendly ghost), a **pumpkin patch** with a prize-winning giant
pumpkin, and a hay-bale **farm**.
Big clumps of leafy canopy (or crater shadow on the moon, striped tents at
camp, or overpasses, station roofs and park trees in the city) hide 8 secret groves: trails, dig sites and treasure
chests (+2 bonus stars) tucked under the leaves. Walk under the canopy and the
leaves part so you can see. Watch for a golden glint through the leaves of a
grove you haven't found yet. The leaf counter in the top bar tracks how many
you've found.

## Treasure map

One of the treasure chests hidden in each world's groves holds a **treasure
map**. Once you have it, press **M** to lay a see-through map of the
whole world over the screen, and **M** again to put it away. It marks every
dig site still waiting to be dug (colored X's, with a star on Challenge Relic
sites), unopened treasure, the goal door, and a blinking red dot for you. You
can keep walking while it's open.

## What it teaches

Each colored X is a different topic (3 questions per dig site):

| Color  | Topic | Examples |
|--------|-------|----------|
| Yellow | Division | facts, sharing into equal groups, missing factors, 2-digit ÷ 1-digit by breaking apart (72 ÷ 6), 3-digit ÷ 1-digit by place value (516 ÷ 3)*, 4-digit ÷ 1-digit near a round number (2,360 ÷ 8)*. Always comes out even. |
| Red    | Perimeter | rectangles, squares, triangles, missing side*, regular polygons* |
| Blue   | Area | counting grid squares, length × width, missing side (area ÷ length), two-part frame problem (perimeter → width → area) |
| Purple | Radius & Diameter | radius ↔ diameter, wheels in a row, circle inside a square* |
| Orange | Measurement Units | big ↔ small units for length (in, ft, yd, cm, m), time (min, hr, days*), weight (oz, lb, g, kg) and capacity (qt, gal); yd↔in*; mixed units like "3 ft 5 in" or "2 hr 15 min"*; story problems that convert and then divide ("a 6 ft ribbon cut into 8 in pieces"), as Part A + Part B for Explorers |
| Pink   | Times As Many & Equations | "30 is 3 times as many as 10" with a tape model, "9 times as much" vs "9 more than" (two-part), find the unknown in x + 14 = 52, 4 × n = 28, w = 4 × 7, 52 - x = 38* |
| White  | Factors & Multiples | list all the factors of 36, factor pairs of 48 (typed as 4 × 12), is 7 a factor of 56?, first five multiples of 9, prime / composite / neither, common factors and multiples, story problems (chairs in equal rows, hot dogs and buns). Big numbers and trickier lists are Expert only*. |

| Teal ★ | Remainder Challenge (bonus) | quotient + remainder (47 ÷ 5 = 9 R 2) as Part A + B, how many left over, cartons you can fill vs. cartons you need, leftover units (50 in = 4 ft 2 in, 135 min = 2 hr 15 min) |

\* Expert rank only. Explorer rank uses smaller numbers and labels every side.

## Challenge Relics

Remainder problems only appear at the 2 bonus **Challenge Relic** dig sites in
each world, marked with a teal X and a little gold star. They're optional
(the temple / manor opens with the 14 regular relics), and the HUD tracks them
in the two small slots at the top right. Many of the problems come from
`division-unit-conversion-problems.md`.

Two-part problems show up as Part A then Part B.

Factors & Multiples problems come straight from `problem-banks/factors.md`;
add a problem there (same format) and it shows up in the game. List answers
can be typed in any order, and pairs either way round (4 × 5 or 5 × 4). A wrong
list says which numbers don't belong and how many are missing, and keeps what
you typed so you can fix it. Yes / no questions show the answer after one try,
since a second guess would give it away.

A wrong answer gets a hint (and the diagram shows a visual hint); a second
wrong answer shows the answer with a worked explanation. Stars are earned for
answers right on the first try.

## Problem banks

Every `problem-banks/*.md` file (except `*.draft.md`) adds problems to a topic.
The header names the topic (`- topic: factors`) or makes a new one
(`- topic_id`, `- name`, `- color`), and says whether to `mode: add` (mixed 50 / 50
with the built-in generator, the default) or `mode: replace`. A problem is
either fixed (question and answer written out) or a template with number slots
(`- n: 12-40`, `- n_expert: 40-100`), a `where` rule, derived values, word lists,
and an answer written as an expression (`factors(n)`). `banks.py` documents the
whole format and `problem-banks/factors-templates.md` has examples.

A problem that can't be used is skipped and listed on the grown-ups screen; the
game keeps going. Check your changes without starting the game:

    ./run.sh --check-banks

It prints five samples of every template (and exits 1 if anything was skipped).

### Choosing topics

The grown-ups area has its own how-to guide (the **HOW-TO** button, or `H`). It opens by
itself the first time, and explains where each feature is and how to add topics.

A new topic (a header with `topic_id`) is off for everyone until a grown-up
turns it on: Grown-ups, pick an explorer, **TOPICS**. Each explorer has their
own list, and new explorers start with the built-in topics. A new game spreads
its 14 relics evenly across the topics that are on, and the final challenge
mixes just those. The game remembers each dig site's topic, so changing the list
affects new games only. With more than 16 topics the screen has pages (the PAGE buttons, or
Page Up and Page Down). `rounding.md`, `place-value-millions.md` and `multiply-divide-tens-hundreds-thousands.md` in
`problem-banks/` are ready-made custom topics.

## Files

- `game.py` – game loop, map, challenge, and celebration screens
- `profiles.py` – explorer profiles, their stats, the grown-up PIN and `settings.json`
- `sky.py` – weather and the day / night cycle
- `worlds.py` – the worlds (jungle, Autumn Hollow, the Lunar Base, the Training Camp and Transit City): original hand-drawn maps, relics and flavor text
- `mapgen.py` – draws a fresh random map for each new game
- `questions.py` – question generators (easy to tweak number ranges here), the
  answer checker, and the glue that turns problem banks into questions
- `banks.py` – loads `problem-banks/*.md`: fixed problems and templates with number slots
- `helptext.py` – the pages of the grown-ups how-to guide (plain data, so it is tested)
- `problem-banks/` – problem files. `factors.md` is the Factors & Multiples bank,
  `factors-templates.md` shows templates, `rounding.md`, `place-value-millions.md` and `multiply-divide-tens-hundreds-thousands.md` are custom topics; `*.draft.md` files are ignored
- `diagrams.py` – pixel diagrams for each question type
- `art.py` – jungle sprites and tiles, plus shared lighting, drawn in code
- `autumn.py` – Autumn Hollow tiles, relics, owl guide and ghost
- `lunar.py` – Lunar Base tiles, relics, robot guide and crater shadows
- `camp.py` – Training Camp tiles, relics, tortoise coach and striped tents
- `city.py` – Transit City tiles, relics, pigeon conductor and the overpass, glass-roof and park-tree covers
- `sound.py` – synthesized chiptune sound effects and jungle animal calls
  (monkey, frog, parrot, toucan, songbird, elephant) and autumn critters
  (owl, crow, cricket, wolf, ghost, cat) that play every few seconds while you
  explore

## Tests

    .venv/bin/python -m pip install pytest
    .venv/bin/python -m pytest
