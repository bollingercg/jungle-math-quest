# Jungle Relic Quest

A blocky pixel-art math adventure for 4th graders. Explore the jungle as an
archaeologist, dig at the X marks, and answer math questions to unearth 12
ancient relics. Find them all to open the Lost Temple for the final challenge!

## Play

    ./run.sh

(First run creates a virtualenv and installs `pygame-ce`.)

- **Arrow keys / WASD** – walk
- **Number keys + Enter** (or click the keypad) – answer
- **H** – ask Professor Tuki for a hint
- **Esc** – leave a dig site / back to menu / quit (from the title screen)
- **F11** – fullscreen

## What it teaches

Each colored X is a different topic (3 questions per dig site):

| Color  | Topic | Examples |
|--------|-------|----------|
| Yellow | Division | facts, sharing into equal groups, missing factors, remainders* , 2-digit ÷ 1-digit* |
| Red    | Perimeter | rectangles, squares, triangles, missing side*, regular polygons* |
| Blue   | Area | counting grid squares, length × width, missing side (area ÷ length), two-part frame problem (perimeter → width → area) |
| Purple | Radius & Diameter | radius ↔ diameter, wheels in a row, circle inside a square* |
| Orange | Inches, Feet & Yards | ft↔in, yd↔ft, yd↔in*, mixed units like "3 ft 5 in"* |
| Pink   | Times As Many & Equations | "30 is 3 times as many as 10" with a tape model, "9 times as much" vs "9 more than" (two-part), find the unknown in x + 14 = 52, 4 × n = 28, w = 4 × 7, 52 - x = 38* |

\* Expert rank only. Explorer rank uses smaller numbers and labels every side.

Two-part problems show up as Part A then Part B.

A wrong answer gets a hint (and the diagram shows a visual hint); a second
wrong answer shows the answer with a worked explanation. Stars are earned for
answers right on the first try.

## Files

- `game.py` – game loop, map, challenge, and celebration screens
- `questions.py` – question generators (easy to tweak number ranges here)
- `diagrams.py` – pixel diagrams for each question type
- `art.py` – all sprites and tiles, drawn in code
- `sound.py` – synthesized chiptune sound effects
