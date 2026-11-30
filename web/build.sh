#!/usr/bin/env bash
# Build the browser version with pygbag into build/web (see web/README.md).
# Set PYTHON to use another interpreter (CI does). Stages only the game's own files so pygbag doesn't pack .venv, .git or anyone's profiles.
set -euo pipefail
cd "$(dirname "$0")/.."
STAGE=build/pygbag-app
rm -rf "$STAGE" && mkdir -p "$STAGE"
cp game.py art.py autumn.py camp.py lunar.py sky.py sound.py mapgen.py worlds.py diagrams.py \
   questions.py banks.py profiles.py helptext.py "$STAGE"/
cp web/main.py "$STAGE"/main.py
cp -r problem-banks "$STAGE"/problem-banks
"${PYTHON:-.venv/bin/python}" -m pygbag ${PYGBAG_FLAGS:-} --build "$STAGE"
echo "built: $STAGE/build/web"
