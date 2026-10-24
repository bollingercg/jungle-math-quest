"""Browser entry point for pygbag: the game's loop is a coroutine, so just run it."""
import asyncio

import pygame  # noqa: F401  pygbag finds what to download by reading the imports in this file
from game import Game

asyncio.run(Game().run())
