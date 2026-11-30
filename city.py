"""Transit City pixel art: city blocks, roads with bus stops, a canal, an airport
apron, a train yard, a bus depot, a subway plaza and a grand old station to reach.
Same 16x16 tile grid and interface as the art in autumn.py.

Everything here is a generic city: no real city, transit agency, airline or
vehicle maker, and no real logos, route maps or station names.

Map legend (see worlds.py): T city block, . sidewalk, , pocket park, : road,
~ canal, = road bridge, # station wall, G station doors, f tarmac / parking lot,
v platform, A airplane, L control tower, N street lamp, V train car, B bus,
P bus stop, C bike rack, Q taxi, W subway entrance.
"""
import math
import random

import pygame

import art
from art import PAL, TILE, TOPIC_COLOR

C = {
    "walk": (196, 196, 204), "walk_d": (160, 160, 172), "walk_l": (222, 222, 230),
    "grass": (88, 186, 84), "grass_l": (130, 214, 104), "grass_d": (60, 150, 70),
    "road": (68, 70, 84), "road_d": (50, 52, 64), "road_l": (92, 94, 110), "curb": (214, 214, 222),
    "paint": (250, 246, 236), "line": (255, 204, 40),
    "water": (40, 140, 170), "water_l": (130, 210, 220), "water_d": (26, 100, 132),
    "rail": (150, 156, 172), "rail_d": (96, 100, 118),
    "stone": (232, 220, 190), "stone_d": (186, 170, 136), "stone_l": (250, 244, 222),
    "copper": (84, 172, 150), "copper_d": (52, 124, 110), "copper_l": (140, 214, 190),
    "arch": (52, 46, 70), "glass": (150, 210, 245), "glass_d": (90, 150, 205), "lit": (255, 222, 120),
    "tarmac": (112, 116, 130), "tarmac_d": (90, 94, 108), "tarmac_l": (134, 138, 152),
    "plat": (214, 192, 150), "plat_d": (184, 160, 120), "plat_l": (236, 220, 184),
    "steel": (200, 206, 220), "steel_d": (124, 132, 154), "steel_l": (242, 246, 252),
    "bus": (40, 120, 210), "bus_d": (24, 80, 160), "taxi": (255, 200, 30), "taxi_d": (210, 150, 10),
    "dirt": (146, 98, 56), "dirt_d": (100, 64, 36),
    "ink": (25, 20, 45), "glow": (255, 236, 130),
}
# building walls: (wall, wall shade, roof, roof shade)
BUILDINGS = [((196, 96, 74), (150, 66, 52), (120, 110, 112), (92, 84, 88)),      # brick
             ((222, 196, 150), (182, 154, 110), (140, 136, 130), (108, 104, 100)),  # sandstone
             ((134, 156, 190), (96, 114, 150), (104, 112, 132), (78, 84, 104)),    # blue glass tower
             ((236, 230, 214), (196, 188, 168), (150, 150, 150), (116, 116, 118)),  # cream
             ((120, 176, 160), (84, 136, 122), (110, 120, 118), (84, 92, 92))]     # teal
CONFETTI = [(255, 210, 40), (60, 170, 255), (255, 90, 90), (120, 220, 120), (250, 250, 250)]
# "crowns" for the drifting leaves and the leafy frame: street trees, (outline, dark, mid, light)
CROWNS = [((24, 90, 46), (46, 140, 62), (90, 196, 82), (170, 236, 120)),
          ((30, 100, 56), (60, 156, 70), (112, 210, 92), (196, 246, 140))]
FRUIT = [(255, 196, 220)]    # pink street-tree blossoms
SHADOW = (24, 30, 64)
SUN = (255, 248, 214)
ROAD = ":="


def _at(grid, r, c):
    return grid[r][c] if 0 <= r < len(grid) and 0 <= c < len(grid[0]) else "T"


# ------------------------------------------------------------------- tiles
def sidewalk_tile(seed):
    """Pale concrete sidewalk slabs."""
    rnd = random.Random(seed)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["walk"])
    pygame.draw.line(s, C["walk_d"], (0, 15), (15, 15))
    pygame.draw.line(s, C["walk_d"], (15, 0), (15, 15))
    pygame.draw.line(s, C["walk_d"], (0, 7), (15, 7))
    pygame.draw.line(s, C["walk_l"], (0, 0), (15, 0))
    pygame.draw.line(s, C["walk_l"], (0, 8), (15, 8))
    for _ in range(4):
        s.set_at((rnd.randrange(15), rnd.randrange(15)), C["walk_d"])
    return s


def grass_tile(seed):
    rnd = random.Random(seed)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["grass"])
    for _ in range(8):
        x, y = rnd.randrange(16), rnd.randrange(15)
        s.set_at((x, y), C["grass_l"])
        s.set_at((x, y + 1), C["grass_d"])
    return s


def park_tile(seed):
    """A pocket park: lawn with a few flowers."""
    rnd = random.Random(seed * 7 + 1)
    s = grass_tile(seed)
    for _ in range(3):
        x, y = rnd.randrange(2, 13), rnd.randrange(3, 13)
        col = rnd.choice(((255, 226, 40), (255, 120, 160), (250, 250, 250)))
        pygame.draw.rect(s, col, (x, y, 2, 2))
        s.set_at((x, y + 2), C["grass_d"])
    return s


def building_tile(r, c, grid, seed):
    """A city block seen from above: flat roofs, with the south face (windows
    and the odd door) showing where the block meets the street."""
    rnd = random.Random(seed * 13 + 5)
    wall, wall_d, roof, roof_d = BUILDINGS[random.Random((r // 3) * 101 + c // 4).randrange(len(BUILDINGS))]
    s = pygame.Surface((TILE, TILE))
    front = _at(grid, r + 1, c) != "T"
    if front:   # the south face
        s.fill(wall)
        top = 0
        if _at(grid, r - 1, c) != "T":   # a one-tile building still shows a strip of roof
            pygame.draw.rect(s, roof, (0, 0, 16, 4))
            pygame.draw.line(s, roof_d, (0, 4), (15, 4))
            top = 5
        for y in range(top + 2, 13, 5):
            for x in (2, 7, 12):
                lit = rnd.random() < 0.3
                pygame.draw.rect(s, C["lit"] if lit else C["glass"], (x, y, 3, 3))
                pygame.draw.line(s, wall_d, (x, y + 3), (x + 2, y + 3))
                if not lit:
                    s.set_at((x, y), (230, 246, 255))
        pygame.draw.rect(s, wall_d, (0, 14, 16, 2))
        if _at(grid, r + 1, c) in ".:f" and rnd.random() < 0.35:   # a street door with an awning
            pygame.draw.rect(s, C["arch"], (6, 10, 4, 6))
            pygame.draw.rect(s, PAL["R"] if seed % 2 else PAL["g"], (5, 9, 6, 2))
        return s
    s.fill(roof)
    for _ in range(5):
        s.set_at((rnd.randrange(16), rnd.randrange(16)), roof_d)
    if _at(grid, r - 1, c) != "T":
        pygame.draw.rect(s, wall_d, (0, 0, 16, 2))
    if _at(grid, r, c - 1) != "T":
        pygame.draw.rect(s, wall_d, (0, 0, 2, 16))
    if _at(grid, r, c + 1) != "T":
        pygame.draw.rect(s, wall_d, (14, 0, 2, 16))
    roll = rnd.random()
    if roll < 0.07:    # an air-conditioning unit
        pygame.draw.rect(s, C["ink"], (4, 4, 7, 6))
        pygame.draw.rect(s, C["steel"], (4, 4, 6, 5))
        pygame.draw.circle(s, C["steel_d"], (7, 6), 2)
    elif roll < 0.1:   # a skylight
        pygame.draw.rect(s, C["glass_d"], (5, 5, 6, 6))
        pygame.draw.line(s, C["glass"], (6, 6), (9, 6))
    elif roll < 0.13:  # a rooftop garden
        pygame.draw.rect(s, C["grass_d"], (3, 3, 10, 10))
        pygame.draw.rect(s, C["grass"], (4, 4, 8, 8))
        s.set_at((6, 6), (255, 120, 160))
    elif roll < 0.15:  # a wooden water tank on legs
        pygame.draw.circle(s, C["dirt_d"], (8, 8), 5)
        pygame.draw.circle(s, C["dirt"], (8, 7), 4)
        pygame.draw.line(s, C["dirt_d"], (4, 7), (12, 7))
    return s


def road_tile(r, c, grid, seed):
    """Asphalt with curbs, a dashed center line on straight stretches and the
    odd zebra crosswalk."""
    s = pygame.Surface((TILE, TILE))
    s.fill(C["road"])
    rnd = random.Random(seed * 3 + 11)
    for _ in range(8):
        s.set_at((rnd.randrange(16), rnd.randrange(16)), C["road_d"] if rnd.random() < 0.5 else C["road_l"])
    up, down = _at(grid, r - 1, c) in ROAD + "G", _at(grid, r + 1, c) in ROAD
    left, right = _at(grid, r, c - 1) in ROAD, _at(grid, r, c + 1) in ROAD
    horiz, vert = (left or right) and not (up or down), (up or down) and not (left or right)
    if horiz:
        if seed % 7 == 0:
            for y in (2, 6, 10):
                pygame.draw.rect(s, C["paint"], (1, y, 14, 2))
        else:
            for x in (1, 9):
                pygame.draw.rect(s, C["line"], (x, 7, 5, 2))
    elif vert:
        if seed % 7 == 0:
            for x in (2, 6, 10):
                pygame.draw.rect(s, C["paint"], (x, 1, 2, 14))
        else:
            for y in (1, 9):
                pygame.draw.rect(s, C["line"], (7, y, 2, 5))
    for side, ok in (("u", up), ("d", down), ("l", left), ("r", right)):
        if not ok:   # a pale curb where the road meets anything else
            rect = {"u": (0, 0, 16, 1), "d": (0, 15, 16, 1), "l": (0, 0, 1, 16), "r": (15, 0, 1, 16)}[side]
            s.fill(C["curb"], rect)
    return s


def water_tile(frame, seed=0):
    """The canal: teal water with drifting ripples."""
    s = pygame.Surface((TILE, TILE))
    s.fill(C["water"])
    for y in (2, 7, 12):
        for x in range(16):
            v = (x + frame * 2 + y * 3 + seed * 5) % 10
            if v in (0, 1):
                s.set_at((x, y), C["water_l"])
            elif v == 5:
                s.set_at((x, y + 1), C["water_d"])
    return s


def bridge_tile(frame):
    """A road bridge over the canal, with steel railings."""
    s = pygame.Surface((TILE, TILE))
    s.fill(C["road"])
    for x in (1, 9):
        pygame.draw.rect(s, C["line"], (x, 7, 5, 2))
    for y in (0, 14):
        pygame.draw.rect(s, C["rail_d"], (0, y, 16, 2))
        pygame.draw.line(s, C["rail"], (0, y), (15, y))
        for x in range(1, 16, 4):
            s.set_at((x, y + 1), C["steel_l"])
    return s


def station_tile(r, c, grid, seed):
    """The Grand Station: a green copper roof on top, then cream stone with tall
    arched windows, and a big clock in the middle of the roof line."""
    s = pygame.Surface((TILE, TILE))
    roof = r == 0 or _at(grid, r - 1, c) not in "#G"
    if roof:
        s.fill(C["copper"])
        for y in range(0, 16, 4):
            pygame.draw.line(s, C["copper_l"], (0, y), (15, y))
            pygame.draw.line(s, C["copper_d"], (0, y + 3), (15, y + 3))
        left = c
        while _at(grid, r, left - 1) == "#":
            left -= 1
        right = c
        while _at(grid, r, right + 1) == "#":
            right += 1
        if c == (left + right) // 2:   # the station clock
            pygame.draw.circle(s, C["ink"], (8, 8), 7)
            pygame.draw.circle(s, C["stone_l"], (8, 8), 6)
            pygame.draw.line(s, C["ink"], (8, 8), (8, 4))
            pygame.draw.line(s, C["ink"], (8, 8), (11, 8))
            pygame.draw.rect(s, PAL["Y"], (7, 0, 2, 1))
        return s
    s.fill(C["stone"])
    pygame.draw.line(s, C["stone_l"], (0, 0), (15, 0))
    pygame.draw.line(s, C["stone_d"], (0, 5), (15, 5))
    pygame.draw.rect(s, C["arch"], (4, 7, 8, 9))
    pygame.draw.circle(s, C["arch"], (8, 7), 4)
    pygame.draw.rect(s, C["glass_d"], (5, 8, 6, 8))
    pygame.draw.circle(s, C["glass_d"], (8, 8), 3)
    pygame.draw.line(s, C["arch"], (8, 4), (8, 15))
    pygame.draw.line(s, C["arch"], (5, 11), (11, 11))
    pygame.draw.line(s, C["stone_d"], (0, 7), (0, 15))
    if (seed // 3) % 2:
        s.set_at((6, 9), C["lit"])
    return s


def gate_tile(open_, t=0.0):
    """The station's big arched double doors."""
    s = station_tile(1, 0, ["#", "#"], 1)
    s.fill(C["stone"], (1, 3, 14, 13))
    pygame.draw.rect(s, C["ink"], (2, 5, 12, 11))
    pygame.draw.circle(s, C["ink"], (8, 6), 6)
    if open_:
        glow = int(200 + 55 * math.sin(t * 6))
        pygame.draw.rect(s, (255, glow, 100), (3, 6, 10, 10))
        pygame.draw.circle(s, (255, glow, 100), (8, 6), 5)
        pygame.draw.rect(s, (255, 252, 220), (6, 8, 4, 8))
    else:
        pygame.draw.rect(s, C["dirt_d"], (3, 6, 10, 10))
        pygame.draw.circle(s, C["dirt_d"], (8, 6), 5)
        pygame.draw.line(s, C["ink"], (8, 2), (8, 15))
        for x in (5, 11):
            pygame.draw.line(s, C["dirt"], (x, 6), (x, 15))
        pygame.draw.rect(s, PAL["Y"], (6, 9, 4, 3))      # padlock
        pygame.draw.line(s, PAL["y"], (7, 8), (8, 8))
        pygame.draw.rect(s, C["ink"], (8, 10, 1, 1))
    pygame.draw.rect(s, PAL["Y"], (7, 0, 2, 2))
    return s


def tarmac_tile(seed):
    """Tarmac or parking-lot concrete, with the odd painted line."""
    rnd = random.Random(seed * 5 + 9)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["tarmac"])
    pygame.draw.line(s, C["tarmac_d"], (0, 15), (15, 15))
    pygame.draw.line(s, C["tarmac_l"], (0, 0), (15, 0))
    for _ in range(6):
        s.set_at((rnd.randrange(16), rnd.randrange(16)), C["tarmac_d"])
    if seed % 5 == 0:
        pygame.draw.rect(s, C["line"], (7, 2, 2, 12))
    elif seed % 5 == 2:
        pygame.draw.rect(s, C["paint"], (0, 7, 16, 1))
    return s


def platform_tile(seed):
    """Station platform pavers, with a bumpy yellow safety strip now and then."""
    rnd = random.Random(seed * 3 + 7)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["plat"])
    for y in (0, 8):
        pygame.draw.line(s, C["plat_d"], (0, y), (15, y))
    for x in (0, 8):
        pygame.draw.line(s, C["plat_d"], (x + (4 if x else 0), 0), (x + (4 if x else 0), 7))
        pygame.draw.line(s, C["plat_d"], (x, 8), (x, 15))
    for _ in range(4):
        s.set_at((rnd.randrange(16), rnd.randrange(16)), C["plat_l"])
    if seed % 4 == 0:
        pygame.draw.rect(s, C["line"], (0, 12, 16, 3))
        for x in range(1, 16, 3):
            s.set_at((x, 13), C["taxi_d"])
    return s


GROUNDS = {"f": tarmac_tile, "v": platform_tile, ",": park_tile}


def ground_for(r, c, grid):
    """The ground tile most common around (r, c), so a dig site or a lone prop
    blends into the tarmac, platform or park instead of sitting on the sidewalk."""
    near = [grid[r + dr][c + dc] for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
            if 0 <= r + dr < len(grid) and 0 <= c + dc < len(grid[0])]
    best = max(GROUNDS, key=near.count)
    return GROUNDS[best] if near.count(best) >= 2 else sidewalk_tile


def airplane_tile(seed, base=None):
    """A little white airplane seen from above, parked nose up."""
    s = (base or tarmac_tile)(seed)
    k, body, shade = C["ink"], C["steel_l"], C["steel_d"]
    pygame.draw.polygon(s, k, [(1, 9), (15, 9), (15, 11), (1, 11)])
    pygame.draw.rect(s, body, (2, 9, 12, 2))            # wings
    pygame.draw.rect(s, k, (6, 0, 4, 16))
    pygame.draw.rect(s, body, (7, 1, 2, 14))            # fuselage
    pygame.draw.rect(s, k, (4, 13, 8, 2))
    pygame.draw.rect(s, body, (5, 13, 6, 1))            # tail
    pygame.draw.rect(s, C["glass_d"], (7, 2, 2, 2))     # cockpit
    s.set_at((8, 14), PAL["R"])
    for x in (4, 11):
        s.set_at((x, 10), shade)
    return s


def tower_tile(seed, base=None):
    """The airport control tower: a tall stem with a glass cab on top."""
    s = (base or tarmac_tile)(seed)
    pygame.draw.ellipse(s, C["tarmac_d"], (3, 13, 10, 3))
    pygame.draw.rect(s, C["ink"], (5, 5, 6, 10))
    pygame.draw.rect(s, C["steel"], (6, 5, 4, 10))
    pygame.draw.line(s, C["steel_l"], (6, 5), (6, 14))
    pygame.draw.rect(s, C["ink"], (2, 0, 12, 6))
    pygame.draw.rect(s, C["glass"], (3, 1, 10, 4))
    pygame.draw.line(s, C["glass_d"], (3, 3), (12, 3))
    s.set_at((8, 0), PAL["R"])
    return s


def lamp_tile(seed, base=None):
    """A street lamp."""
    s = (base or sidewalk_tile)(seed)
    pygame.draw.ellipse(s, C["walk_d"], (4, 13, 8, 3))
    pygame.draw.line(s, C["ink"], (7, 4), (7, 14))
    pygame.draw.line(s, C["steel_d"], (8, 4), (8, 14))
    pygame.draw.rect(s, C["ink"], (4, 1, 8, 4))
    pygame.draw.rect(s, C["glow"], (5, 2, 6, 2))
    return s


def train_tile(r, c, grid, seed, base=None):
    """One car of a train seen from above: a silver roof with a colored stripe,
    coupled to the cars beside it."""
    s = (base or platform_tile)(seed)
    k = C["ink"]
    pygame.draw.rect(s, C["rail_d"], (0, 2, 16, 12))      # the track bed
    for x in range(1, 16, 4):
        pygame.draw.line(s, C["dirt_d"], (x, 2), (x, 13))
    pygame.draw.line(s, C["rail"], (0, 4), (15, 4))
    pygame.draw.line(s, C["rail"], (0, 11), (15, 11))
    x0 = 0 if _at(grid, r, c - 1) == "V" else 2
    x1 = 15 if _at(grid, r, c + 1) == "V" else 13
    pygame.draw.rect(s, k, (x0, 3, x1 - x0 + 1, 10))
    pygame.draw.rect(s, C["steel"], (x0 + 1, 4, x1 - x0 - 1, 8))
    pygame.draw.line(s, C["steel_l"], (x0 + 1, 4), (x1 - 1, 4))
    pygame.draw.rect(s, PAL["R"] if (c // 3) % 2 else PAL["b"], (x0 + 1, 7, x1 - x0 - 1, 2))
    if x0 == 0 and x1 == 15:
        pygame.draw.line(s, C["steel_d"], (0, 4), (0, 11))   # the gap between two cars
    pygame.draw.rect(s, C["steel_d"], (6, 5, 4, 1))           # a roof vent
    return s


def bus_tile(seed, base=None):
    """A city bus parked nose-out: big windshield, headlights and a route sign."""
    s = (base or tarmac_tile)(seed)
    k = C["ink"]
    pygame.draw.ellipse(s, C["tarmac_d"], (1, 13, 14, 3))
    pygame.draw.rect(s, k, (2, 0, 12, 15))
    pygame.draw.rect(s, C["bus"], (3, 1, 10, 13))
    pygame.draw.rect(s, k, (4, 1, 8, 2))
    pygame.draw.rect(s, C["lit"], (5, 1, 6, 1))             # route sign
    pygame.draw.rect(s, C["glass_d"], (4, 4, 8, 5))
    pygame.draw.line(s, C["glass"], (5, 5), (8, 5))
    pygame.draw.rect(s, C["bus_d"], (3, 10, 10, 1))
    for x in (4, 11):
        s.set_at((x, 12), C["glow"])
    pygame.draw.rect(s, k, (2, 15, 3, 1))
    pygame.draw.rect(s, k, (11, 15, 3, 1))
    return s


def busstop_tile(seed, base=None):
    """A bus stop: a sign on a pole beside a little bench."""
    s = (base or sidewalk_tile)(seed)
    pygame.draw.rect(s, C["ink"], (2, 10, 9, 3))
    pygame.draw.rect(s, C["dirt"], (3, 10, 7, 2))       # bench
    pygame.draw.line(s, C["ink"], (3, 13), (3, 14))
    pygame.draw.line(s, C["ink"], (9, 13), (9, 14))
    pygame.draw.line(s, C["ink"], (12, 5), (12, 15))
    pygame.draw.line(s, C["steel_d"], (13, 5), (13, 15))
    pygame.draw.circle(s, C["ink"], (12, 4), 4)
    pygame.draw.circle(s, C["bus"], (12, 4), 3)
    pygame.draw.rect(s, C["paint"], (10, 3, 5, 2))      # a white stripe across the sign
    return s


def bikerack_tile(seed, base=None):
    """A bike rack with one bike locked to it."""
    s = (base or sidewalk_tile)(seed)
    k = C["ink"]
    for x in (2, 8):
        pygame.draw.rect(s, k, (x, 6, 5, 8))
        pygame.draw.rect(s, s.get_at((0, 4)), (x + 1, 7, 3, 7))
        pygame.draw.line(s, C["steel"], (x, 6), (x + 4, 6))
    pygame.draw.circle(s, k, (4, 12), 3, 1)                 # the bike's wheels
    pygame.draw.circle(s, k, (12, 12), 3, 1)
    pygame.draw.line(s, PAL["R"], (4, 12), (8, 8))
    pygame.draw.line(s, PAL["R"], (8, 8), (12, 12))
    pygame.draw.line(s, PAL["R"], (8, 8), (7, 5))
    pygame.draw.line(s, k, (6, 5), (9, 5))
    return s


def taxi_tile(seed, base=None):
    """A yellow taxi waiting at the stand, seen from above."""
    s = (base or sidewalk_tile)(seed)
    k = C["ink"]
    pygame.draw.rect(s, k, (3, 1, 10, 15))
    pygame.draw.rect(s, C["taxi"], (4, 2, 8, 13))
    pygame.draw.rect(s, C["glass_d"], (5, 4, 6, 2))
    pygame.draw.rect(s, C["glass_d"], (5, 11, 6, 2))
    for x in range(4, 12, 2):                              # a checkered stripe on the roof
        s.set_at((x, 8), k)
        s.set_at((x + 1, 7), k)
    pygame.draw.rect(s, C["paint"], (7, 7, 2, 2))           # roof light
    pygame.draw.line(s, C["taxi_d"], (11, 2), (11, 14))
    return s


def subway_tile(seed, base=None):
    """A subway entrance: stairs going down between railings, with a round green lamp."""
    s = (base or sidewalk_tile)(seed)
    k = C["ink"]
    pygame.draw.rect(s, k, (2, 4, 12, 12))
    for i, y in enumerate(range(5, 16, 2)):
        shade = 150 - i * 22
        pygame.draw.rect(s, (shade, shade, shade + 10), (3, y, 10, 2))
    pygame.draw.line(s, C["steel_l"], (2, 4), (2, 15))
    pygame.draw.line(s, C["steel_l"], (13, 4), (13, 15))
    pygame.draw.line(s, k, (14, 0), (14, 4))
    pygame.draw.circle(s, k, (14, 2), 2)
    pygame.draw.circle(s, PAL["G"], (14, 2), 1)
    return s


def map_tile(ch, r, c, grid, seed):
    if ch == "T":
        return building_tile(r, c, grid, seed)
    if ch == ",":
        return park_tile(seed)
    if ch == ":":
        return road_tile(r, c, grid, seed)
    if ch == "#":
        return station_tile(r, c, grid, seed)
    if ch == "f":
        return tarmac_tile(seed)
    if ch == "v":
        return platform_tile(seed)
    base = ground_for(r, c, grid)
    if ch == "A":
        return airplane_tile(seed, base if base is not sidewalk_tile else tarmac_tile)
    if ch == "L":
        return tower_tile(seed, base if base is not sidewalk_tile else tarmac_tile)
    if ch == "N":
        return lamp_tile(seed, base)
    if ch == "V":
        return train_tile(r, c, grid, seed, base if base is not sidewalk_tile else platform_tile)
    if ch == "B":
        return bus_tile(seed, base if base is not sidewalk_tile else tarmac_tile)
    if ch == "P":
        return busstop_tile(seed, base)
    if ch == "C":
        return bikerack_tile(seed, base)
    if ch == "Q":
        return taxi_tile(seed, base)
    if ch == "W":
        return subway_tile(seed, base)
    return sidewalk_tile(seed)


def dig_tile(seed, topic, base=None):
    """A patch of dug-up pavement marked with a big painted X."""
    s = (base or sidewalk_tile)(seed)
    pygame.draw.ellipse(s, C["dirt_d"], (1, 4, 14, 11))
    pygame.draw.ellipse(s, C["dirt"], (2, 4, 12, 9))
    col = TOPIC_COLOR[topic]
    for i in range(6):  # chunky X
        for dx in (0, 1):
            s.set_at((4 + i + dx, 5 + i), col)
            s.set_at((10 - i + dx, 5 + i), col)
    return s


def dug_tile(seed, topic, base=None):
    s = (base or sidewalk_tile)(seed)
    pygame.draw.ellipse(s, C["dirt"], (1, 5, 14, 10))
    pygame.draw.ellipse(s, C["ink"], (4, 7, 8, 5))
    pygame.draw.line(s, PAL["n"], (12, 1), (12, 9))  # little flag
    pygame.draw.rect(s, TOPIC_COLOR[topic], (8, 1, 4, 3))
    return s


def chest_tile(open_, seed):
    """A lost suitcase with straps and a luggage tag (open and empty once found)."""
    s = sidewalk_tile(seed)
    k = C["ink"]
    pygame.draw.ellipse(s, C["walk_d"], (1, 12, 14, 4))
    pygame.draw.rect(s, k, (5, 2, 6, 3))
    pygame.draw.rect(s, s.get_at((0, 4)), (6, 3, 4, 2))     # handle
    pygame.draw.rect(s, k, (1, 4, 14, 10))
    pygame.draw.rect(s, (176, 90, 50), (2, 5, 12, 8))
    pygame.draw.rect(s, (214, 130, 80), (2, 5, 12, 2))
    for x in (4, 11):
        pygame.draw.rect(s, (110, 60, 32), (x, 5, 1, 8))     # straps
    if open_:
        pygame.draw.rect(s, k, (3, 6, 10, 6))
    else:
        pygame.draw.rect(s, C["paint"], (12, 9, 3, 3))       # luggage tag
        s.set_at((6, 6), (255, 255, 255))
        pygame.draw.line(s, PAL["Y"], (7, 9), (8, 9))         # clasp
    return s


# ----------------------------------------------------------- secret spots
def _cover_shape(cells, seed):
    """The solid outline shared by every kind of cover, and its top-left in map pixels."""
    pad = 8
    rows = [r for r, _ in cells]
    cols = [c for _, c in cells]
    x0, y0 = min(cols) * TILE - pad, min(rows) * TILE - pad
    w = (max(cols) - min(cols) + 1) * TILE + 2 * pad + 4
    h = (max(rows) - min(rows) + 1) * TILE + 2 * pad + 6
    rnd = random.Random(seed)
    union = pygame.Surface((w, h), pygame.SRCALPHA)
    for r, c in cells:   # a solid square per tile (so no gaps), rounded off with a circle
        cx, cy = c * TILE - x0 + 8, r * TILE - y0 + 8
        pygame.draw.rect(union, (255, 255, 255), (cx - 8, cy - 8, TILE, TILE))
        pygame.draw.circle(union, (255, 255, 255), (cx + rnd.randint(-1, 1), cy + rnd.randint(-1, 1)),
                           rnd.randint(9, 11))
    return union, x0, y0, w, h, rnd


def _overpass(cloth, w, h, rnd):
    """A highway overpass deck: asphalt lanes with dashed lines."""
    cloth.fill(C["road"])
    for y in range(6, h, 12):
        for x in range(rnd.randrange(8), w, 10):
            pygame.draw.rect(cloth, C["paint"], (x, y, 5, 1))
    for y in range(0, h, 24):
        pygame.draw.rect(cloth, C["line"], (0, y, w, 1))
    for _ in range(w * h // 60):
        cloth.set_at((rnd.randrange(w), rnd.randrange(h)), C["road_l"])


def _glass_roof(cloth, w, h, rnd):
    """A station's iron-framed glass roof."""
    cloth.fill((54, 64, 88))
    for y in range(0, h, 6):
        for x in range(0, w, 6):
            pygame.draw.rect(cloth, C["glass_d"], (x + 1, y + 1, 5, 5))
            cloth.set_at((x + 2, y + 2), C["glass"])
    for x in range(-h, w, 18):   # a sheen across the panes
        pygame.draw.line(cloth, (196, 232, 252), (x, h), (x + h, 0))


def _park_trees(cloth, w, h, rnd):
    """The canopy of a stand of park trees."""
    dd, d, mid, l = CROWNS[rnd.randrange(len(CROWNS))]
    cloth.fill(d)
    for _ in range(w * h // 40):
        x, y = rnd.randrange(w), rnd.randrange(h)
        pygame.draw.circle(cloth, dd, (x + 1, y + 1), 4)
        pygame.draw.circle(cloth, mid, (x, y), 3)
        cloth.set_at((x - 1, y - 1), l)
    for _ in range(w * h // 300):
        cloth.set_at((rnd.randrange(w), rnd.randrange(h)), FRUIT[0])


COVERS = (_overpass, _glass_roof, _park_trees)


def canopy(cells, seed):
    """Whatever hides a secret spot: a highway overpass, a glass station roof or
    a stand of park trees (the seed picks). Returns the surface (per-pixel alpha)
    and its top-left in map pixels, like the leafy canopies in the other worlds."""
    union, x0, y0, w, h, rnd = _cover_shape(cells, seed)
    cloth = pygame.Surface((w, h), pygame.SRCALPHA)
    COVERS[seed % len(COVERS)](cloth, w, h, rnd)
    cloth.blit(union, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    shadow = pygame.Surface((w, h), pygame.SRCALPHA)
    shadow.blit(union, (3, 4))
    shadow.fill((0, 0, 0, 90), special_flags=pygame.BLEND_RGBA_MIN)
    s.blit(shadow, (0, 0))
    s.blit(cloth, (0, 0))
    mask = pygame.mask.from_surface(cloth, 200)
    edge = C["curb"] if seed % len(COVERS) == 0 else C["ink"]   # overpasses get a pale concrete barrier
    for outline in mask.connected_components():
        pts = outline.outline()
        if len(pts) > 2:
            pygame.draw.lines(s, edge, True, pts, 2 if edge == C["curb"] else 1)
    return s, (x0, y0)


def backdrop(surf, t=0, seed=4):
    """Fill the whole low-res surface with a city scene (for menus): blocks of
    buildings with streets, lamps, bus stops and taxis between them."""
    rnd = random.Random(seed)
    w, h = surf.get_size()
    rows, cols = h // TILE + 1, w // TILE + 1
    grid = [["T"] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if r % 5 == 3 or c % 7 == 5:
                grid[r][c] = ":"
            elif r % 5 in (2, 4) or c % 7 in (4, 6):
                grid[r][c] = "."
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "." and rnd.random() < 0.12:
                grid[r][c] = rnd.choice("NPCW")
            elif grid[r][c] == ":" and rnd.random() < 0.06:
                grid[r][c] = "Q"
    for r in range(rows):
        for c in range(cols):
            surf.blit(map_tile(grid[r][c], r, c, grid, r * 37 + c * 11), (c * TILE, r * TILE))


# --------------------------------------------------------------- sprites
# Conductor Coo: a friendly city pigeon in a conductor's cap.
PIGEON = [
    "..bbbbb.........",
    ".bbYbbbb........",
    "bbbbbbbbbb......",
    "..LLLLL.........",
    "..LKLLLO........",
    "..GPPPP.........",
    ".GPPGDDDDDD.....",
    ".DDDDDDLLLDDDD..",
    "..DDDDDDLLLDDDDD",
    "...DDDDDDDDDD...",
    ".....O...O......",
    "....OO..OO......",
]

ROOF = [
    "....K....",
    "...KCK...",
    "..KCCCK..",
    ".KCKCKCK.",
    "KCCKCKCCK",
    "LL.....LL",
    "LL.....LL",
]


def _ring(spokes, rim, hub, inner=3.6, outer=5.7):
    """A wheel: a rim, a hub and `spokes` spokes."""
    rows = []
    for y in range(12):
        row = ""
        for x in range(12):
            dx, dy = x - 5.5, y - 5.5
            d = math.hypot(dx, dy)
            ang = (math.atan2(dy, dx) + math.pi) / (2 * math.pi) * spokes
            if inner <= d <= outer:
                row += rim
            elif d < 1.6:
                row += hub
            elif d < inner and abs(ang - round(ang)) < 0.12:
                row += "D"
            else:
                row += "."
        rows.append(row)
    return rows


def _clock():
    """A round station clock showing ten past ten."""
    rows = []
    for y in range(12):
        row = ""
        for x in range(12):
            d = math.hypot(x - 5.5, y - 5.5)
            row += "K" if 4.8 <= d <= 5.9 else "W" if d < 4.8 else "."
        rows.append(row)
    rows = [list(r) for r in rows]
    for i in range(4):
        rows[5 - i][5] = "K"       # the minute hand, straight up
        rows[5][5 + i // 2 + 1] = "K"   # the hour hand
    rows[1][5] = rows[1][6] = "R"
    return ["".join(r) for r in rows]


RELIC_ROWS = {
    "token": [
        "...yyyyyy...",
        "..yYYYYYYy..",
        ".yYWYYYYYYy.",
        "yYYYYyyYYYYy",
        "yYYYy..yYYYy",
        "yYYYy..yYYYy",
        "yYYYYyyYYYYy",
        ".yYYYYYYYYy.",
        "..yYYYYYYy..",
        "...yyyyyy...",
    ],
    "ticket": [
        "............",
        "TTTTTTTTTTTT",
        "TRRRRRRRRRRT",
        "TTTTTTTT.TTT",
        "TKKKKTTTTTTT",
        "TTTTTTTT.TTT",
        "TKKTKKTTTTTT",
        "TTTTTTTT.TTT",
        "TRRRRRRRRRRT",
        "TTTTTTTTTTTT",
    ],
    "cap": [
        "...bbbbbb...",
        "..bbbbbbbb..",
        ".bbbbYYbbbb.",
        ".bbbbYYbbbb.",
        ".bbbbbbbbbb.",
        ".yyyyyyyyyy.",
        "KKKKKKKKKKKK",
        "..KKKKKKKK..",
    ],
    "bell": [
        ".....nn.....",
        "....yYYy....",
        "...yYWYYy...",
        "...yYWYYy...",
        "..yYYYYYYy..",
        "..yYYYYYYy..",
        ".yYYYYYYYYy.",
        "yyyyyyyyyyyy",
        ".....yy.....",
    ],
    "clock": _clock(),
    "lantern": [
        "....KKKK....",
        "....K..K....",
        "..DDDDDDDD..",
        "..DRRRRRRD..",
        "..DRYYYYRD..",
        "..DRYWYYRD..",
        "..DRYYYYRD..",
        "..DRRRRRRD..",
        "..DDDDDDDD..",
        "...DDDDDD...",
    ],
    "steering": _ring(3, "K", "D"),
    "bikewheel": _ring(8, "L", "D", inner=4.4),
    "suitcase": [
        "....nnnn....",
        "....n..n....",
        "NNNNNNNNNNNN",
        "NTNNNNNNNNTN",
        "NTNNNYNNNNTN",
        "NTNNNNNNNNTN",
        "NTNNNNNNNNTN",
        "NTNNNNNNNNTN",
        "NNNNNNNNNNNN",
        ".K........K.",
    ],
    "wings": [
        "............",
        "YYYY....YYYY",
        ".YYYY..YYYY.",
        "..YYYYYYYY..",
        "...yYBByy...",
        "....yBBy....",
        ".....yy.....",
    ],
    "locomotive": [
        "..KK........",
        "..RR...RRRR.",
        "..RR...RCCR.",
        "RRRRRRRRCCR.",
        "RRRRRRRRRRRR",
        "RYRRRRRRRRRR",
        "RRRRRRRRRRRR",
        ".KK..KK..KK.",
        ".KK..KK..KK.",
    ],
    "trafficlight": [
        "....KKKK....",
        "...KDDDDK...",
        "...KDRRDK...",
        "...KDRRDK...",
        "...KDYYDK...",
        "...KDYYDK...",
        "...KDGGDK...",
        "...KDGGDK...",
        "...KDDDDK...",
        "....KKKK....",
        ".....DD.....",
    ],
    "routemap": [
        "WWWWWWWWWWWW",
        "WRRRRRRRRWWW",
        "WWWWWWWWRWWW",
        "WWBBBBWWRWWW",
        "WWBWWBBBKBBW",
        "WWBWWWWWRWWW",
        "WGGGGGKGRWWW",
        "WWWWWWBWRWWW",
        "WWWWWWBWRRRW",
        "WWWWWWWWWWWW",
    ],
    "pass": [
        "............",
        "CCCCCCCCCCCC",
        "CWWWCCCCCCCC",
        "CWSSWCKKKKCC",
        "CWSSWCCCCCCC",
        "CWWWWCKKKCCC",
        "CCCCCCCCCCCC",
        "CYYYYYYYYYYC",
        "CCCCCCCCCCCC",
    ],
    "jet": [
        ".....YY.....",
        ".....YY.....",
        "....YYYY....",
        "....YWYY....",
        ".YYYYYYYYYY.",
        "YYYYYYYYYYYY",
        ".....YY.....",
        ".....YY.....",
        "...YYYYYY...",
        "....yyyy....",
    ],
    "keys": [
        "..yyy.......",
        ".y...y......",
        ".y...y......",
        "..yyy.......",
        "...Y........",
        "...Y..YY....",
        "...YYYY.....",
        "...Y........",
        "...YYY......",
        "...Y........",
        "...YYY......",
    ],
}
CHALLENGE_RELICS = [("jet", "Golden Jet"), ("keys", "Station Master's Keys")]

RELICS = [  # (key, name, topic)
    ("token", "Brass Transit Token", "division"),
    ("ticket", "Punched Train Ticket", "division"),
    ("cap", "Conductor's Cap", "perimeter"),
    ("bell", "Trolley Bell", "perimeter"),
    ("clock", "Station Clock", "area"),
    ("lantern", "Signal Lantern", "area"),
    ("steering", "Bus Steering Wheel", "radius"),
    ("bikewheel", "Shiny Bike Wheel", "radius"),
    ("suitcase", "Travel Suitcase", "units"),
    ("wings", "Pilot Wings Pin", "units"),
    ("locomotive", "Toy Locomotive", "equations"),
    ("trafficlight", "Tiny Traffic Light", "equations"),
    ("routemap", "Route Map", "factors"),
    ("pass", "Rider's Bus Pass", "factors"),
]
