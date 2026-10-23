"""Lunar Base pixel art: boulders, craters, a rille to bridge, solar farms and a
moon base. Same 16x16 tile grid and interface as the art in autumn.py.

Map legend (see worlds.py): T boulders / crater wall, . regolith, , small crater
or footprints, : rover tracks, ~ rille (a deep moon canyon), = gantry bridge,
# base hull, G airlock, f landing-pad plating, A solar array, V parked rover,
N radio antenna, L lander.
"""
import math
import random

import pygame

import art
from art import PAL, TILE, TOPIC_COLOR

C = {
    "reg": (158, 156, 168), "reg_l": (198, 196, 210), "reg_d": (112, 110, 128),
    "rock": (122, 118, 138), "rock_l": (178, 174, 196), "rock_d": (76, 72, 96), "rock_dd": (44, 42, 62),
    "track": (128, 124, 142), "track_d": (94, 90, 112), "track_l": (176, 172, 190),
    "hull": (206, 212, 224), "hull_l": (240, 244, 252), "hull_d": (150, 158, 180), "hull_dd": (92, 100, 124),
    "window": (90, 210, 255), "window_l": (205, 246, 255),
    "plate": (98, 106, 128), "plate_d": (68, 74, 98), "plate_l": (144, 154, 178),
    "panel": (32, 64, 156), "panel_l": (96, 150, 235), "panel_d": (18, 36, 100),
    "rille": (16, 18, 44), "rille_l": (68, 76, 140), "rille_d": (6, 8, 24), "star": (150, 215, 255),
    "foil": (232, 190, 62), "foil_d": (176, 130, 30), "foil_l": (255, 232, 130),
    "orange": (255, 140, 30), "orange_d": (200, 90, 10),
    "wheel": (40, 40, 56), "ink": (25, 20, 45), "glow": (120, 230, 255),
}
DUST = [(206, 204, 220), (164, 162, 184), (238, 238, 248), (255, 214, 140)]
# "crowns" for the drifting dust and rock frame over the map: (outline, dark, mid, light)
CROWNS = [
    ((80, 78, 100), (118, 116, 140), (160, 158, 182), (206, 204, 226)),
    ((70, 68, 92), (104, 102, 128), (146, 144, 170), (192, 190, 214)),
]
FRUIT = []
TWIG = (130, 128, 150)
SHADOW = (6, 8, 30)          # the black of space
SUN = (255, 250, 235)        # hard, white sunlight


def _specks(s, rnd, n, dark, light):
    for _ in range(n):
        x, y = rnd.randrange(16), rnd.randrange(15)
        s.set_at((x, y), light)
        s.set_at((x, y + 1), dark)


# ------------------------------------------------------------------- tiles
def regolith_tile(seed):
    """Grey moon dust with a few pebbles."""
    rnd = random.Random(seed)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["reg"])
    _specks(s, rnd, 8, C["reg_d"], C["reg_l"])
    for _ in range(2):
        x, y = rnd.randrange(1, 14), rnd.randrange(1, 14)
        pygame.draw.rect(s, C["rock_d"], (x, y + 1, 2, 1))
        pygame.draw.rect(s, C["rock_l"], (x, y, 2, 1))
    return s


def pocked_tile(seed):
    """Regolith with a small crater or a trail of boot prints."""
    rnd = random.Random(seed * 7 + 1)
    s = regolith_tile(seed)
    if rnd.random() < 0.65:
        cx, cy, rx, ry = rnd.randrange(6, 11), rnd.randrange(7, 11), rnd.randrange(4, 6), rnd.randrange(2, 4)
        pygame.draw.ellipse(s, C["reg_l"], (cx - rx - 1, cy - ry - 1, 2 * rx + 3, 2 * ry + 3))
        pygame.draw.ellipse(s, C["reg_d"], (cx - rx, cy - ry, 2 * rx + 1, 2 * ry + 1))
        pygame.draw.ellipse(s, C["track_d"], (cx - rx + 1, cy - ry + 1, 2 * rx - 1, 2 * ry - 1))
    else:
        for i in range(3):  # boot prints marching across
            x, y = 2 + i * 5 + rnd.randrange(2), 4 + (i % 2) * 6
            pygame.draw.rect(s, C["reg_d"], (x, y, 3, 4))
            pygame.draw.rect(s, C["reg_l"], (x, y, 3, 1))
            pygame.draw.rect(s, C["reg_d"], (x + 1, y + 4, 2, 2))
    return s


def boulder_tile(seed):
    """Heaps of jagged grey boulders: the moon's answer to the jungle canopy."""
    rnd = random.Random(seed * 13 + 5)
    s = regolith_tile(seed)
    rocks = [(8, 8, 7.5)] if rnd.random() < 0.4 else [(5, 9, 5.5), (11, 7, 5.5), (9, 11, 4)]
    for cx, cy, rad in rocks:
        sides = 8
        pts = [(cx + math.cos(k * 2 * math.pi / sides) * rad * rnd.uniform(0.78, 1.05),
                cy + math.sin(k * 2 * math.pi / sides) * rad * rnd.uniform(0.72, 1.0)) for k in range(sides)]
        pygame.draw.polygon(s, C["rock_dd"], [(x + 0.5, y + 1) for x, y in pts])
        pygame.draw.polygon(s, C["rock_d"], pts)
        pygame.draw.polygon(s, C["rock"], [(cx + (x - cx) * 0.8 - 0.8, cy + (y - cy) * 0.8 - 0.8) for x, y in pts])
        pygame.draw.polygon(s, C["rock_l"], [(cx + (x - cx) * 0.4 - 1.8, cy + (y - cy) * 0.4 - 1.8) for x, y in pts])
    for _ in range(4):  # pits and glints
        x, y = rnd.randrange(3, 13), rnd.randrange(3, 12)
        s.set_at((x, y), C["rock_dd"])
        s.set_at((x + 1, y - 1), C["hull_l"])
    return s


def track_tile(seed):
    """Packed regolith with the tread marks of a rover."""
    rnd = random.Random(seed * 3 + 11)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["track"])
    for _ in range(6):
        x, y = rnd.randrange(15), rnd.randrange(15)
        s.set_at((x, y), C["track_d"])
        s.set_at((x + 1, y), C["track_l"])
    for y in range(1, 16, 3):  # tread dashes
        if rnd.random() < 0.5:
            s.set_at((4, y), C["track_d"])
            s.set_at((11, y), C["track_d"])
    return s


def rille_tile(frame, seed=0):
    """A deep moon canyon: starlight glints drift across the dark."""
    s = pygame.Surface((TILE, TILE))
    s.fill(C["rille"])
    for y in (2, 7, 12):
        for x in range(16):
            v = (x + frame * 2 + y * 3 + seed * 5) % 10
            if v in (0, 1):
                s.set_at((x, y), C["rille_l"])
            elif v == 5:
                s.set_at((x, y + 1), C["rille_d"])
    sx = (frame * 3 + seed * 7) % 16  # a distant star twinkles in the depths
    sy = 9 + seed % 3
    s.set_at((sx, sy), C["star"])
    if frame % 2:
        s.set_at(((sx + 1) % 16, sy), C["rille_l"])
        s.set_at((sx, sy - 1), C["rille_l"])
    return s


water_tile = rille_tile    # the interface name game.py draws river tiles by


def bridge_tile(frame):
    """A steel gantry across the rille."""
    s = rille_tile(frame, 3)
    for y in range(0, 16, 4):
        pygame.draw.rect(s, C["plate"], (2, y, 12, 3))
        pygame.draw.line(s, C["plate_d"], (2, y + 2), (13, y + 2))
        s.set_at((3, y), C["plate_l"])
        s.set_at((12, y), C["plate_l"])
    pygame.draw.line(s, C["hull"], (1, 0), (1, 15))
    pygame.draw.line(s, C["hull"], (14, 0), (14, 15))
    for y in (1, 9):
        s.set_at((1, y), C["orange"])
        s.set_at((14, y), C["orange"])
    return s


def base_tile(r, c, grid, seed):
    """The moon base: a domed roof on the top row, then white hull panels with
    round windows."""
    rnd = random.Random(seed * 17 + 2)
    s = pygame.Surface((TILE, TILE))
    roof = r == 0 or grid[r - 1][c] not in "#G"
    if roof:
        s.fill(C["hull_d"])
        for y in range(0, 16, 5):
            pygame.draw.line(s, C["hull_dd"], (0, y + 4), (15, y + 4))
            pygame.draw.line(s, C["hull"], (0, y + 3), (15, y + 3))
        for x in (3, 11):
            pygame.draw.line(s, C["hull_dd"], (x, 0), (x, 15))
        if (c * 7 + r) % 5 == 0:  # a little dish on the roof
            pygame.draw.ellipse(s, C["hull_l"], (4, 3, 8, 5))
            pygame.draw.ellipse(s, C["hull_dd"], (5, 4, 6, 3))
            s.set_at((8, 5), C["orange"])
        return s
    s.fill(C["hull"])
    for y in (4, 10, 15):  # panel seams
        pygame.draw.line(s, C["hull_d"], (0, y), (15, y))
    pygame.draw.line(s, C["hull_l"], (0, 0), (15, 0))
    if (c + r * 3) % 3 != 1:  # round porthole
        pygame.draw.circle(s, C["hull_dd"], (8, 8), 5)
        pygame.draw.circle(s, C["window"], (8, 8), 4)
        pygame.draw.circle(s, C["window_l"], (7, 7), 2)
        pygame.draw.line(s, C["hull_dd"], (4, 8), (12, 8))
    else:
        pygame.draw.rect(s, C["orange"], (0, 5, 16, 2))  # hazard stripe
    for _ in range(3):  # rivets
        s.set_at((rnd.randrange(16), rnd.choice((2, 12))), C["hull_dd"])
    return s


def gate_tile(open_, t=0.0):
    """The base's airlock door."""
    s = base_tile(1, 0, ["#", "#"], 99)
    pygame.draw.rect(s, C["hull_dd"], (2, 1, 12, 15))
    pygame.draw.rect(s, C["ink"], (3, 2, 10, 14))
    if open_:
        glow = int(200 + 55 * math.sin(t * 6))
        pygame.draw.rect(s, (glow, 255, 255), (4, 3, 8, 13))
        pygame.draw.rect(s, (255, 255, 255), (6, 5, 4, 11))
        light = (80, 255, 130)
    else:
        pygame.draw.rect(s, C["plate"], (4, 3, 4, 13))   # two sliding doors
        pygame.draw.rect(s, C["plate_l"], (8, 3, 4, 13))
        pygame.draw.line(s, C["ink"], (8, 3), (8, 15))
        for y in (4, 8, 12):
            pygame.draw.rect(s, C["orange"], (4, y, 8, 1))
        light = (255, 60, 70)
    pygame.draw.rect(s, light, (7, 0, 2, 1))   # status light over the door
    return s


def plating_tile(seed):
    """Landing-pad plating bolted down in squares."""
    rnd = random.Random(seed * 5 + 9)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["plate"])
    for k in (0, 8):
        pygame.draw.line(s, C["plate_d"], (0, k), (15, k))
        pygame.draw.line(s, C["plate_d"], (k, 0), (k, 15))
        pygame.draw.line(s, C["plate_l"], (0, k + 1), (15, k + 1))
    for x, y in ((2, 2), (6, 2), (2, 6), (6, 6), (10, 10), (14, 14), (10, 14), (14, 10)):
        s.set_at((x, y), C["plate_d"])
    if rnd.random() < 0.3:  # scuffs of moon dust
        for _ in range(4):
            s.set_at((rnd.randrange(16), rnd.randrange(16)), C["reg"])
    return s


GROUNDS = {"f": plating_tile}


def ground_for(r, c, grid):
    """The ground tile most common around (r, c), so a dig site or a lone prop
    sits on landing-pad plating instead of a square of dust."""
    near = [grid[r + dr][c + dc] for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
            if 0 <= r + dr < len(grid) and 0 <= c + dc < len(grid[0])]
    best = max(GROUNDS, key=near.count)
    return GROUNDS[best] if near.count(best) >= 2 else regolith_tile


def solar_tile(seed, base=None):
    """A solar array: a tilted blue panel on a stand."""
    s = (base or regolith_tile)(seed)
    pygame.draw.ellipse(s, C["reg_d"], (2, 12, 12, 3))
    pygame.draw.rect(s, C["hull_dd"], (7, 9, 2, 6))
    pygame.draw.polygon(s, C["hull"], [(1, 9), (4, 1), (15, 1), (12, 9)])
    pygame.draw.polygon(s, C["panel"], [(2, 8), (5, 2), (14, 2), (11, 8)])
    for k in (1, 2):  # cell grid
        y = 2 + k * 2
        pygame.draw.line(s, C["panel_l"], (5 - k * 1, y), (14 - k * 1, y))
    for x in (7, 10):
        pygame.draw.line(s, C["panel_d"], (x, 2), (x - 2, 8))
    s.set_at((6, 3), C["window_l"])
    return s


def rover_tile(seed, base=None):
    """A parked moon rover."""
    s = (base or regolith_tile)(seed)
    pygame.draw.ellipse(s, C["reg_d"], (1, 12, 14, 4))
    pygame.draw.rect(s, C["hull_dd"], (2, 6, 12, 6))
    pygame.draw.rect(s, C["hull_l"], (2, 6, 12, 5))
    pygame.draw.rect(s, C["orange"], (2, 9, 12, 2))
    pygame.draw.rect(s, C["window"], (9, 4, 4, 3))
    pygame.draw.line(s, C["hull_dd"], (4, 6), (4, 1))   # antenna
    s.set_at((4, 1), (255, 60, 70))
    for x in (4, 8, 12):
        pygame.draw.circle(s, C["ink"], (x, 13), 2)
        s.set_at((x, 13), C["plate_l"])
    return s


def antenna_tile(seed, base=None):
    """A radio dish on a pole with a blinking light."""
    s = (base or regolith_tile)(seed)
    pygame.draw.ellipse(s, C["reg_d"], (3, 13, 10, 3))
    pygame.draw.rect(s, C["hull_dd"], (7, 7, 2, 8))
    pygame.draw.polygon(s, C["hull_dd"], [(1, 3), (14, 3), (11, 8), (4, 8)])
    pygame.draw.polygon(s, C["hull_l"], [(2, 3), (13, 3), (10, 7), (5, 7)])
    pygame.draw.line(s, C["hull_dd"], (8, 3), (8, 0))
    s.set_at((8, 0), (255, 60, 70) if seed % 2 else C["orange"])
    return s


def lander_tile(seed, base=None):
    """The old lunar lander, wrapped in gold foil."""
    s = (base or regolith_tile)(seed)
    pygame.draw.ellipse(s, C["plate_d"], (1, 13, 14, 3))
    for x0, x1 in ((3, 1), (12, 14)):  # spindly legs and footpads
        pygame.draw.line(s, C["hull_d"], (x0, 8), (x1, 14))
        pygame.draw.rect(s, C["hull"], (x1 - 1, 14, 3, 1))
    pygame.draw.rect(s, C["foil_d"], (3, 8, 10, 4))
    pygame.draw.rect(s, C["foil"], (3, 7, 10, 4))
    pygame.draw.polygon(s, C["foil_d"], [(4, 7), (6, 2), (10, 2), (12, 7)])
    pygame.draw.polygon(s, C["foil"], [(5, 7), (6, 3), (9, 3), (10, 7)])
    pygame.draw.rect(s, C["window"], (7, 4, 2, 2))
    s.set_at((4, 8), C["foil_l"])
    s.set_at((6, 9), C["foil_l"])
    return s


def map_tile(ch, r, c, grid, seed):
    if ch == "T":
        return boulder_tile(seed)
    if ch == ",":
        return pocked_tile(seed)
    if ch == ":":
        return track_tile(seed)
    if ch == "#":
        return base_tile(r, c, grid, seed)
    if ch == "f":
        return plating_tile(seed)
    if ch == "A":
        return solar_tile(seed, ground_for(r, c, grid))
    if ch == "V":
        return rover_tile(seed, ground_for(r, c, grid))
    if ch == "N":
        return antenna_tile(seed, ground_for(r, c, grid))
    if ch == "L":
        return lander_tile(seed, ground_for(r, c, grid))
    return regolith_tile(seed)


def dig_tile(seed, topic, base=None):
    s = (base or regolith_tile)(seed)
    pygame.draw.ellipse(s, C["reg_l"], (1, 3, 14, 11))
    pygame.draw.ellipse(s, C["track_d"], (2, 4, 12, 9))
    pygame.draw.ellipse(s, C["rock_d"], (3, 6, 10, 6))
    col = TOPIC_COLOR[topic]
    for i in range(6):  # chunky X
        for dx, dy in ((0, 0), (1, 0)):
            s.set_at((4 + i + dx, 5 + i), col)
            s.set_at((10 - i + dx, 5 + i), col)
    return s


def dug_tile(seed, topic, base=None):
    s = (base or regolith_tile)(seed)
    pygame.draw.ellipse(s, C["reg_l"], (1, 5, 14, 10))
    pygame.draw.ellipse(s, C["ink"], (4, 7, 8, 5))
    pygame.draw.line(s, PAL["L"], (12, 1), (12, 9))  # little flag
    pygame.draw.rect(s, TOPIC_COLOR[topic], (8, 1, 4, 3))
    return s


def chest_tile(open_, seed):
    """A sealed supply crate (empty once you've opened it)."""
    s = regolith_tile(seed)
    k = C["ink"]
    pygame.draw.ellipse(s, C["reg_d"], (1, 12, 14, 4))
    pygame.draw.rect(s, k, (2, 4, 12, 11))
    pygame.draw.rect(s, C["hull_d"], (3, 5, 10, 9))
    pygame.draw.rect(s, C["hull"], (3, 5, 9, 8))
    pygame.draw.rect(s, C["orange"], (3, 8, 10, 2))
    pygame.draw.rect(s, k, (7, 8, 2, 2))
    pygame.draw.line(s, k, (3, 5), (12, 5))
    if open_:
        pygame.draw.rect(s, k, (3, 4, 10, 3))
        pygame.draw.line(s, C["hull"], (3, 3), (12, 3))
    else:  # a glow leaks round the lid
        s.set_at((4, 5), C["glow"])
        s.set_at((11, 5), C["glow"])
        pygame.draw.rect(s, PAL["Y"], (6, 3, 4, 1))
    return s


def canopy(cells, seed):
    """Deep crater shadow: a smooth pool as black as space, with a sunlit rim on its
    upper-left edge and a few glints of starlight. Returns the surface (per-pixel
    alpha) and its top-left in map pixels, like the leafy canopies in the other worlds."""
    pad = 8
    rows = [r for r, _ in cells]
    cols = [c for _, c in cells]
    x0, y0 = min(cols) * TILE - pad, min(rows) * TILE - pad
    w = (max(cols) - min(cols) + 1) * TILE + 2 * pad + 4
    h = (max(rows) - min(rows) + 1) * TILE + 2 * pad + 6
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    rnd = random.Random(seed)
    pools = [(c * TILE - x0 + 8 + rnd.randint(-1, 1), r * TILE - y0 + 8 + rnd.randint(-1, 1), rnd.randint(9, 11))
             for r, c in cells]
    for x, y, rad in pools:  # soft shadow thrown onto the ground round the rim
        pygame.draw.circle(s, (0, 0, 0, 90), (x + 2, y + 3), rad + 2)
    for x, y, rad in pools:  # the lit rim, catching the sun from the upper left
        pygame.draw.circle(s, (186, 188, 210), (x - 1, y - 1), rad + 1)
        pygame.draw.circle(s, (120, 120, 148), (x + 1, y + 1), rad + 1)
    for x, y, rad in pools:
        pygame.draw.circle(s, (8, 10, 26), (x, y), rad)
    for r, c in cells:   # a solid square per tile, so no gaps show between the circles
        pygame.draw.rect(s, (8, 10, 26), (c * TILE - x0, r * TILE - y0, TILE, TILE))
    mask = pygame.mask.from_surface(s, 254)
    for _ in range(len(cells) * 3):  # starlight glints
        x, y = rnd.randrange(w), rnd.randrange(h)
        if mask.get_at((x, y)) and s.get_at((x, y))[:3] == (8, 10, 26):
            s.set_at((x, y), rnd.choice(((110, 150, 230), (190, 215, 255), (255, 255, 255))))
    return s, (x0, y0)


def _earth(surf, cx, cy, r):
    """Earth hanging in the black sky: ocean, continents, cloud wisps and a shaded edge."""
    size = 2 * r + 2
    disc = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.circle(disc, (255, 255, 255), (r + 1, r + 1), r)
    earth = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.circle(earth, (40, 110, 220), (r + 1, r + 1), r)
    rnd = random.Random(5)
    for _ in range(4):  # continents
        x, y = r + 1 + rnd.randint(-r // 2, r // 2), r + 1 + rnd.randint(-r // 2, r // 2)
        pygame.draw.circle(earth, (60, 190, 90), (x, y), rnd.randint(2, r // 2))
    for dx, dy in ((-3, -5), (2, 2), (-1, 6)):
        pygame.draw.rect(earth, (255, 255, 255), (r + 1 + dx, r + 1 + dy, 4, 1))
    shade = pygame.Surface((size, size), pygame.SRCALPHA)  # a crescent of night on the lower right
    pygame.draw.circle(shade, (10, 20, 70, 120), (r + 1, r + 1), r)
    pygame.draw.circle(shade, (0, 0, 0, 0), (r - 2, r - 2), r)
    earth.blit(shade, (0, 0))
    earth.blit(disc, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)   # clip everything to the disc
    pygame.draw.circle(surf, (20, 40, 120), (cx, cy), r + 1)
    surf.blit(earth, (cx - r - 1, cy - r - 1))


def backdrop(surf, t=0, seed=4):
    """Fill the whole low-res surface with moonscape (for menus), Earth rising."""
    rnd = random.Random(seed)
    w, h = surf.get_size()
    for ty in range(0, h, TILE):
        for tx in range(0, w, TILE):
            r = rnd.random()
            if r < 0.5:
                tile = boulder_tile(tx * 31 + ty)
            elif r < 0.7:
                tile = pocked_tile(tx + ty * 7)
            else:
                tile = regolith_tile(tx * 3 + ty)
            surf.blit(tile, (tx, ty))
    _earth(surf, w - 30, 32, 13)


# --------------------------------------------------------------- sprites
# Professor Beep: a friendly little rover robot.
BEEP = [
    "......R.......",
    "......K.......",
    "...DDDDDDDD...",
    "..DLLLLLLLLD..",
    ".DLKKKKKKKKLD.",
    ".DLKCCKKCCKLD.",
    ".DLKCCKKCCKLD.",
    ".DLKKKKKKKKLD.",
    "..DLLRRRRLLD..",
    "...DDDDDDDD...",
    "..BBBBBBBBBB..",
    ".BBYYBBBBYYBB.",
    "LBBBBBBBBBBBBL",
    "LBBWWWWWWWWBBL",
    ".BBBBBBBBBBBB.",
    "..KK.K..K.KK..",
]

CRATER = [
    "..LLLLL..",
    ".LDDDDDL.",
    "LDDKKKDDL",
    "LDKKKKKDL",
    "LDDKKKDDL",
    ".LDDDDDL.",
    "..LLLLL..",
]

RELIC_ROWS = {
    "moonrock": [
        "............",
        "...LLLLLL...",
        "..LWWLLLLD..",
        ".LWLLLLLLLD.",
        ".LLLLCLLLLD.",
        "LLLLLLLLLDDL",
        "LLWLLLLLLLDD",
        ".LLLLLLLDDD.",
        ".DLLLLDDDD..",
        "..DDDDDDD...",
        "............",
    ],
    "helmet": [
        "............",
        "...WWWWWW...",
        "..WWWWWWWL..",
        ".WWKKKKKKWL.",
        ".WKYYYYYYKWL",
        ".WKYWYYYYKWL",
        ".WKYYYYYYKWL",
        ".WWKKKKKKWLL",
        "..WWWWWWWLL.",
        "..LDDDDDDLL.",
        "...DDDDDD...",
    ],
    "flag": [
        "............",
        ".nRRRRRRRRR.",
        ".nWWWWWWWWW.",
        ".nBBBWRRRRR.",
        ".nBWBWWWWWW.",
        ".nBBBRRRRRR.",
        ".nWWWWWWWWW.",
        ".nRRRRRRRRR.",
        ".n..........",
        ".n..........",
        "LLLLLL......",
    ],
    "wheel": [
        "....KKKK....",
        "..KKDDDDKK..",
        ".KDDLLLLDDK.",
        ".KDLLKKLLDK.",
        "KDLLKWWKLLDK",
        "KDLLKWWKLLDK",
        ".KDLLKKLLDK.",
        ".KDDLLLLDDK.",
        "..KKDDDDKK..",
        "....KKKK....",
    ],
    "solarcell": [
        "............",
        ".LLLLLLLLLL.",
        ".LBBLBBLBBL.",
        ".LBCLBBLBCL.",
        ".LLLLLLLLLL.",
        ".LBBLBBLBBL.",
        ".LBBLBCLBBL.",
        ".LLLLLLLLLL.",
        "......L.....",
        ".....LLL....",
        "............",
    ],
    "satellite": [
        "............",
        ".....KK.....",
        "....KRRK....",
        "BBBB.YY.BBBB",
        "BCBB.YY.BBCB",
        "BBBBYYYYBBBB",
        "BCBB.YY.BBCB",
        "BBBB.yy.BBBB",
        "....yyyy....",
        "............",
    ],
    "globe": [
        "....KKKK....",
        "..KKBBBBKK..",
        ".KBBGGBBBBK.",
        ".KBGGGGBWBK.",
        "KBBBGGBBBBBK",
        "KBBBBBBGGBBK",
        "KBWBBBBGGGBK",
        ".KBBBBBGGBK.",
        ".KBBBBBBBBK.",
        "..KKbbbbKK..",
        "....KKKK....",
    ],
    "medal": [
        "....yyyy....",
        "..yyYYYYyy..",
        ".yYYWWWYYYy.",
        ".yYWWYYYYYy.",
        "yYYWWYYYYYYy",
        "yYYWWYYYYYYy",
        ".yYWWYYYYYy.",
        ".yYYWWWYYYy.",
        "..yyYYYYyy..",
        "....yyyy....",
    ],
    "rocket": [
        ".....RR.....",
        "....RRRR....",
        "...WWWWWW...",
        "...WWCCWW...",
        "...WWCCWW...",
        "...WWWWWW...",
        "..RWWWWWWR..",
        ".RRWWDDWWRR.",
        ".RR.WWWW.RR.",
        "....OOOO....",
        ".....YY.....",
    ],
    "telescope": [
        "............",
        "..LL........",
        ".LCCLYYYYY..",
        ".LCCLYWYYYy.",
        "..LLyyyyyyy.",
        "......nn....",
        ".....n..n...",
        "....n....n..",
        "...n......n.",
        "............",
    ],
    "oxygen": [
        ".....DD.....",
        "....DLLD....",
        "...BBBBBB...",
        "...BWBBBB...",
        "...BWBBBB...",
        "...WWWWWW...",
        "...BBBBBB...",
        "...BCCCBB...",
        "...BBBBBB...",
        "...bbbbbb...",
    ],
    "chip": [
        "..L.L.L.L.L.",
        ".gGGGGGGGGg.",
        "LgGKKKKKKGgL",
        ".gGKYYYYKGg.",
        "LgGKYWYYKGgL",
        ".gGKYYYYKGg.",
        "LgGKKKKKKGgL",
        ".gGGGGGGGGg.",
        "..L.L.L.L.L.",
    ],
    "airkey": [
        "............",
        ".YYYY.......",
        "YWyyyY......",
        "Yy..yYYYYYYY",
        "YyyyyYyyyyyy",
        ".YYYY...Y.Y.",
        "........y.y.",
    ],
    "comet": [
        "W...........",
        ".C.C........",
        "..CC.C......",
        "...CCC......",
        "....CCCCCC..",
        "..C.CCWWWCC.",
        "....CWWWWWC.",
        ".C..CCWWWCC.",
        "......CCCCC.",
        "............",
    ],
    "capsule": [
        "....LLLL....",
        "...LWWLLD...",
        "..LLLLLLLD..",
        "..YYYYYYYY..",
        "..LLCCCCLD..",
        "..LLCWWCLD..",
        "..LLCCCCLD..",
        "..YYYYYYYY..",
        "..LLLLLLLD..",
        "...LLLLLD...",
        "....DDDD....",
    ],
    "meteorite": [
        "....nnnn....",
        "..nnDDDDnn..",
        ".nDDODDDDDn.",
        ".nDOYODDDDn.",
        "nDDDOODDDODn",
        "nDDDDDDDOYDn",
        "nDODDDDDDODn",
        ".nDOYODDDDn.",
        ".nDDODDDDDn.",
        "..nnDDDDnn..",
        "....nnnn....",
    ],
}
CHALLENGE_RELICS = [("capsule", "Mission Time Capsule"), ("meteorite", "Glowing Meteorite")]

RELICS = [  # (key, name, topic)
    ("moonrock", "Sparkling Moon Rock", "division"),
    ("helmet", "Astronaut's Helmet", "division"),
    ("flag", "Mission Flag", "perimeter"),
    ("wheel", "Lost Rover Wheel", "perimeter"),
    ("solarcell", "Solar Panel Cell", "area"),
    ("satellite", "Tiny Satellite", "area"),
    ("globe", "Earth Globe", "radius"),
    ("medal", "Golden Moon Medal", "radius"),
    ("rocket", "Mini Rocket", "units"),
    ("telescope", "Brass Telescope", "units"),
    ("oxygen", "Oxygen Tank", "equations"),
    ("chip", "Computer Chip", "equations"),
    ("airkey", "Airlock Key", "factors"),
    ("comet", "Comet Crystal", "factors"),
]
