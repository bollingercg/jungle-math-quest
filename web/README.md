# Browser build

The game runs in a browser through [pygbag](https://github.com/pygame-web/pygbag), which compiles
pygame-ce games to WebAssembly. This folder holds what that needs. See "Known gaps".

Play it at **https://bollingercg.github.io/jungle-math-quest/**. Every merge to `main` runs the tests,
rebuilds, and republishes it (`.github/workflows/pages.yml`). Pull requests build and test but don't publish.

    .venv/bin/python -m pip install pygbag
    ./web/build.sh                                   # builds into build/pygbag-app/build/web
    .venv/bin/python -m pygbag --bind localhost --port 8000 build/pygbag-app    # then open http://localhost:8000

- Test with pygbag's own server on port 8000. On the host name `localhost` the page looks for its
  runtime at `localhost:8000`, so a plain `python -m http.server` fails there. To test the built files
  the way GitHub Pages serves them, use any static server and open it as `127.0.0.1` instead.
- `main.py` must `import pygame` itself, or pygbag doesn't know to download it.
- The finished `build/web` folder is plain static files, so any static host can serve it, including a
  sub-path like `/jungle-math-quest/`. The page fetches the Python and pygame runtime from pygame-web.github.io every time.

## What changes in the browser

| | Desktop | Browser |
|---|---|---|
| Game loop | `asyncio.run(Game().run())` | the same coroutine, driven by `web/main.py` |
| Window sizing | sized to 90% of the desktop | skipped (`WEB` in `game.py`): that call crashes the browser build |
| Profiles, PIN, settings | JSON files | `localStorage` (`BrowserBackend` in `profiles.py`): files are wiped on reload |
| Problem banks | read from `problem-banks/` | bundled into the build, so a bank change needs a rebuild |

## Known gaps

- Touch controls (`touch.py`) appear after the first finger touch: a D-pad, tap-to-walk, buttons for the
  map's keys, and a letter keyboard for names. Tested with synthetic touch events in desktop Chromium,
  not yet on a real iPad or Chromebook.
- pygbag sizes the canvas before the game picks its 1280 x 720 mode, so `game.py` sends one window
  `resize` event on the first frame; without it the game is squeezed into a square.
- Sound is built and runs without errors, but has not been heard in a real browser.
- Quit and F11 (full screen) are untested in the browser.
- The runtime is loaded from a third-party CDN, so the game needs that site to be up.
- Tested only in headless Chromium on a desktop.
