#!/usr/bin/env bash
# Launch Jungle Relic Quest (creates the virtualenv on first run)
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
    python3 -m venv .venv && .venv/bin/pip install -q pygame-ce
fi
if [ "$1" = "--make-template" ]; then
    shift
    exec .venv/bin/python make_template.py "$@"
fi
if [ "$1" = "--check-banks" ]; then
    exec .venv/bin/python questions.py --check-banks
fi
exec .venv/bin/python game.py
