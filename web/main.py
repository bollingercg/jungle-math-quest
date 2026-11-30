"""Browser entry point for pygbag: the game's loop is a coroutine, so just run it.

The game is imported inside main(), not at the top: with a top-level `from game import Game`
the browser build stalled on "Loading, please wait" before the game started.
Any crash is printed to the browser console (F12), since a web page has no terminal.
"""
import asyncio
import traceback

import pygame  # noqa: F401  pygbag finds what to download by reading the imports in this file


async def main():
    try:
        from game import Game
        await Game().run()
    except Exception:
        import platform
        platform.window.console.error("Jungle Math Quest crashed:\n" + traceback.format_exc())


asyncio.run(main())
