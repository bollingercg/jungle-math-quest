"""Touch-screen controls: tap-to-walk paths, the D-pad, and the on-screen letter keyboard.

This is grid and screen geometry only (no drawing), so it is tested without a display.
Positions are in full-size screen pixels (1280 x 720); map tiles are (x, y) = (column, row).
"""
from collections import deque

import pygame

STEPS = ((0, -1), (0, 1), (-1, 0), (1, 0))


def walk_path(start, goal, can_end, can_pass):
    """Shortest list of single steps from start to goal (start left out, goal last), or [] if none.

    can_pass(x, y): the explorer may walk through this tile on the way.
    can_end(x, y): the explorer may stop here. A dig site or locked door can be a destination,
    but a route never walks through one by accident.
    """
    if start == goal or not can_end(*goal):
        return []
    came = {start: None}
    todo = deque([start])
    while todo:
        x, y = todo.popleft()
        for dx, dy in STEPS:
            nxt = (x + dx, y + dy)
            if nxt in came:
                continue
            if nxt == goal:
                came[nxt] = (x, y)
                path = []
                while nxt != start:
                    path.append(nxt)
                    nxt = came[nxt]
                return path[::-1]
            if can_pass(*nxt):
                came[nxt] = (x, y)
                todo.append(nxt)
    return []


# ---------------------------------------------------------------- D-pad
DPAD_KEY = 84                 # each arrow button is this many pixels square
DPAD_CENTER = (24 + DPAD_KEY * 3 // 2, 712 - DPAD_KEY * 3 // 2)   # bottom-left corner of the map


def dpad():
    """[(rect, (dx, dy))] for the four arrow buttons, in a plus shape."""
    cx, cy = DPAD_CENTER
    return [(pygame.Rect(cx - DPAD_KEY // 2 + dx * DPAD_KEY, cy - DPAD_KEY // 2 + dy * DPAD_KEY,
                         DPAD_KEY, DPAD_KEY), (dx, dy)) for dx, dy in STEPS]


def dpad_dir(pos):
    """Which way the arrow under pos points, or None."""
    return next((d for rect, d in dpad() if rect.collidepoint(pos)), None)


# --------------------------------------------------------- letter keyboard
KEY_W, KEY_H, KEY_GAP = 72, 58, 8
ROWS = ["qwertyuiop", "asdfghjkl'", "zxcvbnm-"]


def keyboard(origin):
    """[(rect, key)] for the on-screen keyboard: letters, ' and -, then "del", " " (space) and "ok"."""
    x0, y0 = origin
    step_x, step_y = KEY_W + KEY_GAP, KEY_H + 6
    keys = [(pygame.Rect(x0 + i * step_x, y0 + r * step_y, KEY_W, KEY_H), k)
            for r, row in enumerate(ROWS) for i, k in enumerate(row)]
    wide = 2 * KEY_W + KEY_GAP
    y3 = y0 + 3 * step_y
    keys.append((pygame.Rect(x0 + 8 * step_x, y0 + 2 * step_y, wide, KEY_H), "del"))
    keys.append((pygame.Rect(x0 + 2 * step_x, y3, 6 * step_x - KEY_GAP, KEY_H), " "))
    keys.append((pygame.Rect(x0 + 8 * step_x, y3, wide, KEY_H), "ok"))
    return keys


def auto_case(name, ch):
    """The letter as it should be added to name: a capital at the start and after a space or -."""
    return ch.upper() if not name or name[-1] in " -" else ch
