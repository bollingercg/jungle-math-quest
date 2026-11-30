#!/usr/bin/env bash
# Build the browser version with pygbag into build/web (see web/README.md).
# Set PYTHON to use another interpreter (CI does). Stages only the game's own files so pygbag doesn't pack .venv, .git or anyone's profiles.
set -euo pipefail
cd "$(dirname "$0")/.."
STAGE=build/pygbag-app
rm -rf "$STAGE" && mkdir -p "$STAGE"
# Every top-level module, so a new one (a world, touch controls) can't be left out of the build.
cp ./*.py "$STAGE"/
cp web/main.py "$STAGE"/main.py
cp -r problem-banks "$STAGE"/problem-banks
"${PYTHON:-.venv/bin/python}" -m pygbag ${PYGBAG_FLAGS:-} --build "$STAGE"
echo "built: $STAGE/build/web"
