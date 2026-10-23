"""Training Camp pixel art: mowed fields, a running track, cones, tires, bleachers
and a stadium to reach. Same 16x16 tile grid and interface as the art in autumn.py.

Everything here is generic gear and scenery: no team, school or league colors,
mascots or names, and nothing that belongs to one particular sport.

Map legend (see worlds.py): T camp trees, . mowed grass, , clover, : running
track, ~ pond, = dock, # stadium wall, G tunnel gate, f training mat, v sand,
B bleachers, C cone, P flagpole, Q tire stack, W water cooler.
"""
import math
import random

import pygame

import art
from art import PAL, TILE, TOPIC_COLOR

C = {
    "grass": (92, 192, 72), "grass_l": (132, 220, 98), "grass_d": (62, 158, 62), "grass_b": (104, 204, 80),
    "trunk": (122, 78, 40), "trunk_d": (84, 52, 28),
    "water": (44, 150, 230), "water_l": (150, 220, 252), "water_d": (28, 105, 195),
    "track": (214, 100, 66), "track_d": (168, 70, 46), "track_l": (240, 142, 100),
    "wall": (222, 214, 198), "wall_d": (170, 160, 142), "wall_l": (248, 244, 232),
    "roof": (74, 90, 120), "roof_d": (48, 60, 86), "roof_l": (116, 134, 166),
    "arch": (58, 52, 76), "band_a": (255, 150, 30), "band_b": (40, 170, 190),
    "mat": (58, 112, 204), "mat_d": (36, 78, 160), "mat_l": (118, 168, 244),
    "sand": (240, 216, 152), "sand_d": (212, 184, 120), "sand_l": (255, 242, 196),
    "steel": (196, 202, 216), "steel_d": (120, 128, 152), "steel_l": (240, 244, 252),
    "cone": (255, 122, 24), "cone_d": (206, 80, 8),
    "tire": (52, 52, 66), "tire_l": (112, 112, 136),
    "dirt": (146, 98, 56), "dirt_d": (100, 64, 36),
    "ink": (25, 20, 45), "glow": (255, 236, 130),
}
CONFETTI = [(255, 70, 90), (255, 210, 40), (60, 180, 255), (90, 220, 120), (255, 110, 210)]
# "crowns" for the drifting leaves and the leafy frame: (outline, dark, mid, light)
CROWNS = [((26, 96, 44), (50, 150, 60), (96, 204, 80), (176, 240, 120)),
          ((34, 110, 50), (64, 168, 66), (118, 220, 90), (200, 250, 140))]
FRUIT = [(255, 240, 120)]    # pale blossoms
SHADOW = (20, 44, 80)
SUN = (255, 250, 200)
PENNANTS = [(230, 60, 70), (50, 130, 230), (250, 200, 40), (60, 180, 100), (170, 90, 220)]
TENTS = [(222, 60, 70), (44, 120, 220), (250, 196, 40), (52, 168, 96), (172, 90, 216), (255, 130, 40)]


# ------------------------------------------------------------------- tiles
def grass_tile(seed):
    """Mowed grass: bands of light and dark run across the whole field."""
    rnd = random.Random(seed)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["grass"])
    s.fill(C["grass_b"], (0, 8, TILE, 8))
    for _ in range(8):
        x, y = rnd.randrange(16), rnd.randrange(15)
        s.set_at((x, y), C["grass_l"])
        s.set_at((x, y + 1), C["grass_d"])
    return s


def clover_tile(seed):
    """Grass with clover and the odd dandelion."""
    rnd = random.Random(seed * 7 + 1)
    s = grass_tile(seed)
    for _ in range(3):
        x, y = rnd.randrange(2, 13), rnd.randrange(3, 13)
        if rnd.random() < 0.6:
            for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):   # a clover leaf cluster
                s.set_at((x + dx, y + dy), C["grass_d"])
            s.set_at((x, y), C["grass_l"])
        else:
            pygame.draw.rect(s, (255, 226, 40), (x, y, 2, 2))
            s.set_at((x, y), (255, 250, 170))
    return s


def tree_tile(seed):
    rnd = random.Random(seed * 13 + 5)
    s = grass_tile(seed)
    if rnd.random() < 0.15:  # the odd tall pine
        dd, d, mid, l = (20, 78, 52), (30, 110, 66), (52, 146, 84), (112, 190, 110)
        pygame.draw.rect(s, C["trunk"], (7, 13, 2, 3))
        for top, half in ((0, 3), (4, 5), (8, 7)):
            pygame.draw.polygon(s, dd, [(8, top), (8 - half - 1, top + 6), (8 + half + 1, top + 6)])
            pygame.draw.polygon(s, d, [(8, top + 1), (8 - half, top + 5), (8 + half, top + 5)])
            pygame.draw.line(s, mid, (8, top + 2), (8 - half + 1, top + 5))
        s.set_at((7, 3), l)
        return s
    dd, d, mid, l = CROWNS[rnd.randrange(len(CROWNS))]
    pygame.draw.rect(s, C["trunk"], (7, 11, 3, 5))
    pygame.draw.line(s, C["trunk_d"], (9, 11), (9, 15))
    pygame.draw.circle(s, dd, (8, 7), 8)
    pygame.draw.circle(s, d, (8, 6), 7)
    pygame.draw.circle(s, mid, (7, 5), 5)
    pygame.draw.circle(s, l, (5, 3), 2)
    for _ in range(6):
        s.set_at((rnd.randrange(3, 13), rnd.randrange(2, 11)), l)
    if rnd.random() < 0.3:  # blossoms
        for _ in range(3):
            s.set_at((rnd.randrange(3, 13), rnd.randrange(3, 11)), FRUIT[0])
    return s


def track_tile(seed):
    """Springy red running-track surface."""
    rnd = random.Random(seed * 3 + 11)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["track"])
    for _ in range(10):
        x, y = rnd.randrange(15), rnd.randrange(15)
        s.set_at((x, y), C["track_d"])
        s.set_at((x + 1, y), C["track_l"])
    if seed % 4 == 0:  # a dash of white lane paint
        pygame.draw.rect(s, (250, 240, 232), (5, 7, 6, 1))
    return s


def water_tile(frame, seed=0):
    """A camp pond: ripples, with little orange marker buoys bobbing about."""
    s = pygame.Surface((TILE, TILE))
    s.fill(C["water"])
    for y in (2, 7, 12):
        for x in range(16):
            v = (x + frame * 2 + y * 3 + seed * 5) % 10
            if v in (0, 1):
                s.set_at((x, y), C["water_l"])
            elif v == 5:
                s.set_at((x, y + 1), C["water_d"])
    if seed % 3 == 0:
        bx, by = (frame * 2 + seed * 3) % 14, 6 + seed % 4
        pygame.draw.rect(s, C["cone"], (bx, by + (frame % 2), 3, 3))
        s.set_at((bx, by + (frame % 2)), (255, 214, 140))
    return s


def bridge_tile(frame):
    """A wooden dock across the pond, with white rails."""
    s = water_tile(frame, 3)
    for y in range(0, 16, 4):
        pygame.draw.rect(s, (200, 150, 90), (2, y, 12, 3))
        pygame.draw.line(s, (140, 96, 54), (2, y + 2), (13, y + 2))
    for x in (1, 14):
        pygame.draw.line(s, (250, 250, 250), (x, 0), (x, 15))
        pygame.draw.line(s, (170, 176, 196), (x + 1 if x == 1 else x - 1, 0), (x + 1 if x == 1 else x - 1, 15))
    return s


def stand_tile(r, c, grid, seed):
    """The grandstand: a slate roof on the top row, then pale concrete with
    dark arches and a bright band of color."""
    rnd = random.Random(seed * 17 + 2)
    s = pygame.Surface((TILE, TILE))
    roof = r == 0 or grid[r - 1][c] not in "#G"
    if roof:
        s.fill(C["roof"])
        for y in range(0, 16, 4):
            pygame.draw.line(s, C["roof_d"], (0, y + 3), (15, y + 3))
            pygame.draw.line(s, C["roof_l"], (0, y), (15, y))
        for x in (0, 8):
            pygame.draw.line(s, C["roof_d"], (x, 0), (x, 15))
        if (c * 7 + r) % 5 == 0:  # a bright pennant on the roof
            pygame.draw.line(s, C["wall_l"], (8, 0), (8, 7))
            pygame.draw.polygon(s, PENNANTS[(c + r) % len(PENNANTS)], [(9, 0), (14, 2), (9, 4)])
        return s
    s.fill(C["wall"])
    band = C["band_a"] if (c // 2) % 2 == 0 else C["band_b"]
    pygame.draw.rect(s, band, (0, 0, 16, 3))
    pygame.draw.line(s, C["wall_l"], (0, 3), (15, 3))
    for x0 in (1, 9):  # tall arches
        pygame.draw.rect(s, C["arch"], (x0 + 1, 8, 5, 8))
        pygame.draw.circle(s, C["arch"], (x0 + 3, 8), 3)
        pygame.draw.line(s, C["wall_d"], (x0, 7), (x0, 15))
    for _ in range(3):  # weathering
        s.set_at((rnd.randrange(16), rnd.randrange(4, 8)), C["wall_d"])
    return s


def gate_tile(open_, t=0.0):
    """The stadium's tunnel gate."""
    s = stand_tile(1, 0, ["#", "#"], 99)
    s.fill(C["wall"], (1, 3, 14, 13))
    pygame.draw.rect(s, C["ink"], (2, 4, 12, 12))
    pygame.draw.circle(s, C["ink"], (8, 6), 6)
    if open_:
        glow = int(200 + 55 * math.sin(t * 6))
        pygame.draw.rect(s, (255, glow, 90), (3, 6, 10, 10))
        pygame.draw.circle(s, (255, glow, 90), (8, 6), 5)
        pygame.draw.rect(s, (255, 252, 220), (6, 8, 4, 8))
    else:  # barred shut
        pygame.draw.rect(s, C["steel_d"], (3, 6, 10, 10))
        pygame.draw.circle(s, C["steel_d"], (8, 6), 5)
        for x in range(4, 13, 3):
            pygame.draw.line(s, C["steel_l"], (x, 2), (x, 15))
        pygame.draw.rect(s, PAL["Y"], (6, 9, 4, 3))      # padlock
        pygame.draw.line(s, PAL["y"], (7, 8), (8, 8))
        pygame.draw.rect(s, C["ink"], (8, 10, 1, 1))
    for x in (2, 12):  # little flags over the entrance
        pygame.draw.rect(s, PENNANTS[x % 5], (x, 0, 2, 2))
    return s


def mat_tile(seed):
    """A blue rubber training mat with seams."""
    rnd = random.Random(seed * 5 + 9)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["mat"])
    pygame.draw.line(s, C["mat_d"], (0, 0), (15, 0))
    pygame.draw.line(s, C["mat_d"], (0, 0), (0, 15))
    pygame.draw.line(s, C["mat_l"], (0, 1), (15, 1))
    pygame.draw.line(s, C["mat_l"], (1, 0), (1, 15))
    for _ in range(5):
        s.set_at((rnd.randrange(2, 16), rnd.randrange(2, 16)), C["mat_d"])
    return s


def sand_tile(seed):
    rnd = random.Random(seed * 3 + 7)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["sand"])
    for _ in range(12):
        x, y = rnd.randrange(15), rnd.randrange(15)
        s.set_at((x, y), C["sand_d"])
        s.set_at((x + 1, y), C["sand_l"])
    return s


GROUNDS = {"f": mat_tile, "v": sand_tile}


def ground_for(r, c, grid):
    """The ground tile most common around (r, c), so a dig site or a lone prop
    blends into the mat or sandpit instead of sitting on a square of grass."""
    near = [grid[r + dr][c + dc] for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
            if 0 <= r + dr < len(grid) and 0 <= c + dc < len(grid[0])]
    best = max(GROUNDS, key=near.count)
    return GROUNDS[best] if near.count(best) >= 2 else grass_tile


def bleacher_tile(seed, base=None):
    """Aluminum bleacher benches stacked in rows, with a stripe of color."""
    s = (base or grass_tile)(seed)
    stripe = PENNANTS[seed % len(PENNANTS)]
    for y in (1, 6, 11):
        pygame.draw.rect(s, C["steel_d"], (0, y + 3, 16, 2))
        pygame.draw.rect(s, C["steel"], (0, y, 16, 3))
        pygame.draw.line(s, C["steel_l"], (0, y), (15, y))
        pygame.draw.rect(s, stripe, (2, y + 1, 12, 1))
    for x in (1, 7, 14):   # supports
        pygame.draw.line(s, C["steel_d"], (x, 4), (x, 15))
    return s


def cone_tile(seed, base=None):
    """A bright orange training cone with a white stripe."""
    s = (base or grass_tile)(seed)
    pygame.draw.ellipse(s, C["grass_d"], (2, 12, 12, 4))
    pygame.draw.rect(s, C["cone_d"], (3, 12, 10, 2))
    pygame.draw.polygon(s, C["cone_d"], [(8, 1), (3, 13), (13, 13)])
    pygame.draw.polygon(s, C["cone"], [(8, 2), (4, 12), (11, 12)])
    pygame.draw.rect(s, (255, 255, 255), (6, 6, 4, 2))
    pygame.draw.rect(s, (255, 255, 255), (5, 9, 6, 1))
    s.set_at((7, 3), (255, 190, 120))
    return s


def flagpole_tile(seed, base=None):
    """A flagpole with a plain colored pennant."""
    s = (base or grass_tile)(seed)
    pygame.draw.ellipse(s, C["grass_d"], (4, 13, 9, 3))
    pygame.draw.line(s, C["steel_l"], (5, 1), (5, 14))
    pygame.draw.line(s, C["steel_d"], (6, 2), (6, 14))
    pygame.draw.polygon(s, PENNANTS[seed % len(PENNANTS)], [(6, 1), (14, 4), (6, 8)])
    s.set_at((7, 3), (255, 255, 255))
    pygame.draw.rect(s, PAL["Y"], (4, 0, 3, 2))
    return s


def tires_tile(seed, base=None):
    """A stack of old tires for the obstacle course."""
    s = (base or sand_tile)(seed)
    pygame.draw.ellipse(s, C["sand_d"], (1, 12, 14, 4))
    for y in (9, 4):
        pygame.draw.ellipse(s, C["ink"], (1, y, 14, 7))
        pygame.draw.ellipse(s, C["tire"], (2, y, 12, 6))
        pygame.draw.ellipse(s, C["tire_l"], (3, y, 6, 2))
        pygame.draw.ellipse(s, C["ink"], (5, y + 2, 6, 3))
    return s


def cooler_tile(seed, base=None):
    """A water cooler: orange barrel with a blue jug on top."""
    s = (base or grass_tile)(seed)
    pygame.draw.ellipse(s, C["grass_d"], (2, 13, 12, 3))
    pygame.draw.rect(s, C["ink"], (3, 6, 10, 9))
    pygame.draw.rect(s, C["cone"], (4, 7, 8, 7))
    pygame.draw.rect(s, (255, 190, 110), (4, 7, 2, 7))
    pygame.draw.rect(s, C["ink"], (7, 10, 3, 2))
    pygame.draw.rect(s, (130, 210, 250), (5, 1, 6, 5))
    pygame.draw.rect(s, (230, 248, 255), (6, 2, 2, 3))
    pygame.draw.rect(s, C["ink"], (4, 0, 8, 1))
    return s


def map_tile(ch, r, c, grid, seed):
    if ch == "T":
        return tree_tile(seed)
    if ch == ",":
        return clover_tile(seed)
    if ch == ":":
        return track_tile(seed)
    if ch == "#":
        return stand_tile(r, c, grid, seed)
    if ch == "f":
        return mat_tile(seed)
    if ch == "v":
        return sand_tile(seed)
    base = ground_for(r, c, grid)
    if ch == "B":
        return bleacher_tile(seed, base)
    if ch == "C":
        return cone_tile(seed, base)
    if ch == "P":
        return flagpole_tile(seed, base)
    if ch == "Q":
        return tires_tile(seed, base if base is not grass_tile else sand_tile)
    if ch == "W":
        return cooler_tile(seed, base)
    return grass_tile(seed)


def dig_tile(seed, topic, base=None):
    s = (base or grass_tile)(seed)
    pygame.draw.ellipse(s, C["dirt_d"], (1, 4, 14, 11))
    pygame.draw.ellipse(s, C["dirt"], (2, 4, 12, 9))
    col = TOPIC_COLOR[topic]
    for i in range(6):  # chunky X
        for dx, dy in ((0, 0), (1, 0)):
            s.set_at((4 + i + dx, 5 + i), col)
            s.set_at((10 - i + dx, 5 + i), col)
    return s


def dug_tile(seed, topic, base=None):
    s = (base or grass_tile)(seed)
    pygame.draw.ellipse(s, C["dirt"], (1, 5, 14, 10))
    pygame.draw.ellipse(s, C["ink"], (4, 7, 8, 5))
    pygame.draw.line(s, PAL["n"], (12, 1), (12, 9))  # little flag
    pygame.draw.rect(s, TOPIC_COLOR[topic], (8, 1, 4, 3))
    return s


def chest_tile(open_, seed):
    """A zipped-up gear duffel bag (unzipped and empty once you've found it)."""
    s = grass_tile(seed)
    k = C["ink"]
    pygame.draw.ellipse(s, C["grass_d"], (1, 12, 14, 4))
    pygame.draw.arc(s, k, (4, 1, 8, 8), 0, math.pi, 1)   # carry strap
    pygame.draw.rect(s, k, (1, 5, 14, 9))
    pygame.draw.rect(s, (40, 100, 210), (2, 6, 12, 7))
    pygame.draw.rect(s, (110, 160, 250), (2, 6, 12, 2))
    pygame.draw.rect(s, (255, 255, 255), (2, 10, 12, 1))
    pygame.draw.rect(s, PAL["Y"], (13, 7, 1, 5))
    if open_:
        pygame.draw.rect(s, k, (3, 5, 10, 3))
    else:  # a glint says there is something inside
        s.set_at((5, 7), (255, 255, 255))
        pygame.draw.line(s, PAL["Y"], (3, 5), (12, 5))
    return s


def canopy(cells, seed):
    """A big striped tent: bright canvas stripes with a dark outline and a shadow
    thrown on the grass. Returns the surface (per-pixel alpha) and its top-left in
    map pixels, like the leafy canopies in the other worlds."""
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
    color = TENTS[seed % len(TENTS)]
    dark = tuple(v * 3 // 5 for v in color)
    light = tuple(min(255, v + 70) for v in color)
    cloth = pygame.Surface((w, h), pygame.SRCALPHA)
    cloth.fill(color)
    for x in range(0, w, 6):          # canvas stripes
        pygame.draw.rect(cloth, (250, 248, 240), (x, 0, 3, h))
    for x in range(0, w, 6):          # a lighter edge on each colored stripe
        pygame.draw.line(cloth, light, (x + 3, 0), (x + 3, h))
    shade = pygame.Surface((w, h), pygame.SRCALPHA)   # the cloth sags into shadow lower down
    for y in range(h):
        pygame.draw.line(shade, (*dark, int(90 * y / h)), (0, y), (w, y))
    cloth.blit(shade, (0, 0))
    cloth.blit(union, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    shadow = pygame.Surface((w, h), pygame.SRCALPHA)
    shadow.blit(union, (3, 4))
    shadow.fill((0, 0, 0, 90), special_flags=pygame.BLEND_RGBA_MIN)
    s.blit(shadow, (0, 0))
    s.blit(cloth, (0, 0))
    mask = pygame.mask.from_surface(cloth, 200)
    for outline in mask.connected_components():
        pts = outline.outline()
        if len(pts) > 2:
            pygame.draw.lines(s, C["ink"], True, pts, 1)
    for _ in range(len(cells) // 3 + 1):  # a few bunting flags along the top
        x = rnd.randrange(w)
        y = next((yy for yy in range(h) if mask.get_at((x, yy))), None)
        if y is not None:
            pygame.draw.polygon(s, PENNANTS[rnd.randrange(5)], [(x, y), (x + 4, y - 1), (x + 1, y - 5)])
    return s, (x0, y0)


def backdrop(surf, t=0, seed=4):
    """Fill the whole low-res surface with the camp grounds (for menus)."""
    rnd = random.Random(seed)
    w, h = surf.get_size()
    for ty in range(0, h, TILE):
        for tx in range(0, w, TILE):
            r = rnd.random()
            if r < 0.4:
                tile = tree_tile(tx * 31 + ty)
            elif r < 0.5:
                tile = cone_tile(tx + ty * 3)
            elif r < 0.55:
                tile = flagpole_tile(tx + ty)
            elif r < 0.7:
                tile = clover_tile(tx + ty * 7)
            else:
                tile = grass_tile(tx * 3 + ty)
            surf.blit(tile, (tx, ty))


# --------------------------------------------------------------- sprites
# Coach Tuck: a friendly tortoise with a ball cap and a whistle.
TORTOISE = [
    "................",
    "....ggggg.BBBB..",
    "..gggGGGggg.BBBb",
    ".gGGgGGgGGggGKGG",
    ".gGgGGgGGgGgGGGG",
    ".ggggggggggGGRRG",
    "..ggggggggg.GGG.",
    "..gG..gG....Y...",
    "..gg..gg........",
]

TENT = [
    "....Y....",
    "...RRR...",
    "..RWWWR..",
    ".RRRWRRR.",
    "RWWRWRWWR",
    "RRRKKKRRR",
    "RRRKKKRRR",
]


def _striped_ball():
    """A plain rainbow practice ball, built from colored wedges."""
    rows = []
    for y in range(12):
        row = ""
        for x in range(12):
            if (x - 5.5) ** 2 + (y - 5.5) ** 2 <= 5.6 ** 2:
                row += "RYWBG"[x * 5 // 12]
            else:
                row += "."
        rows.append(row)
    return rows


def _hoop():
    """A hula hoop: a ring of colored bands."""
    rows = []
    for y in range(12):
        row = ""
        for x in range(12):
            d = math.hypot(x - 5.5, y - 5.5)
            if 3.6 <= d <= 5.7:
                row += "RYBG"[int((math.atan2(y - 5.5, x - 5.5) + math.pi) / (2 * math.pi) * 8) % 4]
            else:
                row += "."
        rows.append(row)
    return rows


RELIC_ROWS = {
    "whistle": [
        "....RRRR....",
        "...R....R...",
        "...R....R...",
        ".YYYYYYYYY..",
        "YWYYYYYYYYYy",
        "YYYYKKYYYYYy",
        "YYYYKKYYYYy.",
        ".yyyyyyyyyy.",
    ],
    "stopwatch": [
        "....LLLL....",
        ".....LL.....",
        "..LLLLLLLL..",
        ".LWWWWKWWWL.",
        ".LWWWWKWWWL.",
        ".LWWWWKKWWL.",
        ".LWWWWWWWWL.",
        ".LWWWWWWWWL.",
        "..LLLLLLLL..",
    ],
    "medal": [
        "..BB....RR..",
        "...BB..RR...",
        "....BBRR....",
        ".....BR.....",
        "....yyyy....",
        "..yyYYYYyy..",
        ".yYYYWYYYYy.",
        ".yYYWYYYYYy.",
        ".yYYYYYYYYy.",
        "..yyYYYYyy..",
        "....yyyy....",
    ],
    "trophy": [
        "..YYYYYYYY..",
        "YYYWYYYYYYYY",
        "Y.YWYYYYYY.Y",
        "Y.YYYYYYYY.Y",
        ".YYYYYYYYYY.",
        "..YYYYYYYY..",
        "....yYYy....",
        ".....YY.....",
        "....yyyy....",
        "..nnnnnnnn..",
        "..nYYYYYYn..",
    ],
    "cone": [
        ".....OO.....",
        "....OOOO....",
        "....WWWW....",
        "...OOOOOO...",
        "...OOOOOO...",
        "..WWWWWWWW..",
        "..OOOOOOOO..",
        ".OOOOOOOOOO.",
        "yyyyyyyyyyyy",
    ],
    "hoop": _hoop(),
    "ball": _striped_ball(),
    "ladder": [
        "............",
        "YYYYYYYYYYYY",
        ".O..O..O..O.",
        ".O..O..O..O.",
        ".O..O..O..O.",
        ".O..O..O..O.",
        "YYYYYYYYYYYY",
    ],
    "bottle": [
        ".....BB.....",
        "....BBBB....",
        "....CCCC....",
        "...CWCCCC...",
        "...CWCCCC...",
        "...CCCCCC...",
        "...WWWWWW...",
        "...CCCCCC...",
        "...CCCCCC...",
        "...bbbbbb...",
    ],
    "sneakers": [
        "............",
        ".RRR........",
        ".RWR........",
        ".RRRR.......",
        ".RRRRRYR....",
        ".RRRRRRRR...",
        ".RRRRRRRRRR.",
        ".RRRRRRRRRRR",
        "WWWWWWWWWWWW",
        "DDDDDDDDDDDD",
    ],
    "pennant": [
        "n...........",
        "nBBBBBBBBBB.",
        "nBBYYBBBBB..",
        "nBBYYYBBB...",
        "nBBBBBBB....",
        "nBBBBB......",
        "nBBB........",
        "n...........",
        "n...........",
        "n...........",
        "nn..........",
    ],
    "clipboard": [
        "....DDDD....",
        "..BBDKKDBB..",
        "..BWWWWWWB..",
        "..BWKKKKWB..",
        "..BWWWWWWB..",
        "..BWKKKKWB..",
        "..BWWWWWWB..",
        "..BWKKWWWB..",
        "..BWWWWWWB..",
        "..BBBBBBBB..",
    ],
    "ribbon": [
        "...BBBBBB...",
        "..BBbBBbBB..",
        ".BBBBBBBBBB.",
        ".BbBBYYBBbB.",
        ".BBBBYYBBBB.",
        ".BBBBBBBBBB.",
        "..BBbBBbBB..",
        "...BBBBBB...",
        "....BB.BB...",
        "....BB..BB..",
        "...BB....BB.",
    ],
    "jersey": [
        "..RRR..RRR..",
        ".RRRRRRRRRR.",
        "RRRRRRRRRRRR",
        "RRRWWWWWRRRR",
        ".RRRRRRWRRR.",
        ".RRRRRWRRRR.",
        ".RRRRWRRRRR.",
        ".RRRRWRRRRR.",
        ".RRRRRRRRRR.",
        ".rrrrrrrrrr.",
    ],
    "scoreboard": [
        "DDDDDDDDDDDD",
        "DKKKKKKKKKKD",
        "DKYYYKKYYYKD",
        "DKYKYKKYKYKD",
        "DKYYYKKYYYKD",
        "DKYKYKKYKYKD",
        "DKYYYKKYYYKD",
        "DKKKKKKKKKKD",
        "DDDDDDDDDDDD",
        "....D..D....",
        "....D..D....",
    ],
    "podium": [
        ".....YY.....",
        "....YYYY....",
        "....YYYY....",
        "....YYYY....",
        "LLLLYYYY....",
        "LLLLYYYYNNNN",
        "LLLLYYYYNNNN",
        "DDDDDDDDDDDD",
    ],
}
CHALLENGE_RELICS = [("scoreboard", "Golden Scoreboard"), ("podium", "Victory Podium")]

RELICS = [  # (key, name, topic)
    ("whistle", "Golden Whistle", "division"),
    ("stopwatch", "Silver Stopwatch", "division"),
    ("medal", "Gold Medal", "perimeter"),
    ("trophy", "Grand Trophy", "perimeter"),
    ("cone", "Lucky Cone", "area"),
    ("hoop", "Spinning Hula Hoop", "area"),
    ("ball", "Rainbow Practice Ball", "radius"),
    ("ladder", "Agility Ladder", "radius"),
    ("bottle", "Water Bottle", "units"),
    ("sneakers", "Springy Sneakers", "units"),
    ("pennant", "Camp Pennant", "equations"),
    ("clipboard", "Coach's Clipboard", "equations"),
    ("ribbon", "Blue Ribbon", "factors"),
    ("jersey", "Lucky Number Jersey", "factors"),
]
