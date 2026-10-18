"""Autumn Hollow pixel art: October trees, corn maze, pumpkins, and a spooky
old manor. Same 16x16 tile grid and interface as the jungle art in art.py."""
import math
import random

import pygame

import art
from art import PAL, TILE, TOPIC_COLOR

C = {
    "grass": (150, 172, 62), "grass_l": (196, 200, 92), "grass_d": (108, 132, 52),
    "trunk": (105, 62, 35), "trunk_d": (70, 40, 25),
    "water": (40, 105, 180), "water_l": (130, 185, 235), "water_d": (25, 68, 145),
    "path": (172, 120, 70), "path_d": (128, 86, 48), "path_l": (208, 162, 106),
    "wall": (92, 66, 112), "wall_d": (58, 40, 78), "wall_l": (132, 102, 150),
    "roof": (62, 42, 86), "roof_d": (38, 26, 58), "roof_l": (96, 70, 122),
    "window": (255, 196, 60), "window_l": (255, 240, 150),
    "corn": (214, 178, 84), "corn_d": (160, 122, 52), "corn_l": (244, 220, 130), "corn_g": (128, 140, 58),
    "dirt": (120, 80, 45), "dirt_d": (85, 55, 32),
    "pumpkin": (245, 128, 22), "pumpkin_d": (198, 82, 12), "pumpkin_l": (255, 182, 72),
    "stem": (88, 108, 40),
    "hay": (232, 192, 92), "hay_d": (186, 142, 56), "hay_l": (255, 228, 150),
    "fence": (152, 102, 58), "fence_d": (98, 64, 36),
    "ink": (25, 20, 45), "glow": (255, 230, 90), "shade": (100, 112, 50),
    "grave": (108, 120, 74), "grave_l": (138, 146, 92), "grave_d": (80, 92, 60),
    "tomb": (150, 150, 168), "tomb_l": (195, 195, 210), "tomb_d": (92, 90, 112),
    "iron": (40, 34, 52), "iron_l": (90, 84, 110),
    "soil": (104, 66, 38), "soil_d": (72, 44, 26), "soil_l": (140, 96, 60),
    "vine": (92, 130, 44), "vine_l": (138, 172, 62),
}
FALLEN = [(232, 92, 30), (210, 48, 40), (248, 188, 40), (158, 72, 32)]
# (outline, fill, midrib) for the drifting foreground leaves
FOLIAGE = [((150, 48, 18), (232, 92, 30), (255, 170, 70)),
           ((120, 20, 30), (210, 48, 40), (250, 110, 80)),
           ((170, 110, 10), (248, 188, 40), (255, 235, 130)),
           ((90, 40, 20), (158, 72, 32), (210, 130, 60))]

# tree crowns: (dark outline, dark, mid, light)
CROWNS = [
    ((150, 48, 18), (208, 88, 24), (244, 138, 30), (255, 198, 82)),     # orange
    ((118, 20, 32), (178, 34, 40), (228, 68, 50), (255, 138, 92)),      # red
    ((168, 108, 10), (218, 158, 20), (248, 204, 48), (255, 240, 140)),  # gold
    ((90, 40, 30), (132, 60, 36), (176, 96, 46), (222, 150, 82)),       # russet
]
PINE = ((20, 70, 50), (30, 100, 65), (50, 135, 80), (110, 180, 100))

SHADOW = (48, 20, 72)        # dusky purple shade
SUN = (255, 214, 150)        # low golden October sun


def _leaves(s, rnd, n, area=(0, 0, 16, 16)):
    x0, y0, w, h = area
    for _ in range(n):
        x, y = rnd.randrange(x0, x0 + w - 1), rnd.randrange(y0, y0 + h)
        col = rnd.choice(FALLEN)
        s.set_at((x, y), col)
        if rnd.random() < 0.5:
            s.set_at((x + 1, y), col)


# ------------------------------------------------------------------- tiles
def grass_tile(seed):
    rnd = random.Random(seed)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["grass"])
    for _ in range(8):
        x, y = rnd.randrange(16), rnd.randrange(15)
        s.set_at((x, y), C["grass_l"])
        s.set_at((x, y + 1), C["grass_d"])
    _leaves(s, rnd, 4)
    return s


def leafpile_tile(seed):
    """Grass with a crunchy leaf pile, mushrooms or acorns."""
    rnd = random.Random(seed * 7 + 1)
    s = grass_tile(seed)
    kind = rnd.random()
    if kind < 0.55:
        cx, cy = rnd.randrange(5, 11), rnd.randrange(7, 11)
        pygame.draw.ellipse(s, (130, 60, 28), (cx - 5, cy - 2, 11, 6))
        for _ in range(26):
            x, y = cx + rnd.randint(-4, 4), cy + rnd.randint(-2, 2)
            s.set_at((x, y), rnd.choice(FALLEN))
    elif kind < 0.8:
        for _ in range(2):  # red-capped toadstools
            x, y = rnd.randrange(3, 12), rnd.randrange(5, 12)
            pygame.draw.rect(s, (240, 230, 200), (x + 1, y + 2, 1, 2))
            pygame.draw.rect(s, (215, 40, 40), (x, y, 3, 2))
            s.set_at((x + 1, y), (255, 255, 255))
    else:
        for _ in range(3):  # acorns
            x, y = rnd.randrange(2, 13), rnd.randrange(3, 13)
            pygame.draw.rect(s, (110, 70, 35), (x, y, 2, 1))
            pygame.draw.rect(s, (200, 140, 60), (x, y + 1, 2, 2))
    return s


def tree_tile(seed):
    rnd = random.Random(seed * 13 + 5)
    s = grass_tile(seed)
    pine = rnd.random() < 0.12
    if pine:  # the odd evergreen among the fall colors
        dd, d, mid, l = PINE
        pygame.draw.rect(s, C["trunk"], (7, 13, 2, 3))
        for k, (top, half) in enumerate(((0, 3), (4, 5), (8, 7))):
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
    for _ in range(3):  # gaps showing bare branches
        x, y = rnd.randrange(3, 13), rnd.randrange(4, 11)
        s.set_at((x, y), C["trunk_d"])
    if rnd.random() < 0.3:  # apples
        for _ in range(3):
            x, y = rnd.randrange(3, 12), rnd.randrange(4, 11)
            pygame.draw.rect(s, (220, 30, 40), (x, y, 2, 2))
            s.set_at((x, y), (255, 120, 120))
    return s


def path_tile(seed):
    rnd = random.Random(seed * 3 + 11)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["path"])
    for _ in range(6):
        x, y = rnd.randrange(15), rnd.randrange(15)
        s.set_at((x, y), C["path_d"])
        s.set_at((x + 1, y), C["path_l"])
    _leaves(s, rnd, 2)
    return s


def water_tile(frame, seed=0):
    s = pygame.Surface((TILE, TILE))
    s.fill(C["water"])
    for y in (2, 7, 12):
        for x in range(16):
            v = (x + frame * 2 + y * 3 + seed * 5) % 10
            if v in (0, 1):
                s.set_at((x, y), C["water_l"])
            elif v == 5:
                s.set_at((x, y + 1), C["water_d"])
    lx = (frame * 3 + seed * 7) % 16  # a fallen leaf floats by
    col = FALLEN[seed % len(FALLEN)]
    pygame.draw.rect(s, col, (lx, 9 + seed % 3, 2, 1))
    s.set_at(((lx + 1) % 16, 8 + seed % 3), col)
    return s


def bridge_tile(frame):
    s = water_tile(frame, 3)
    for y in range(0, 16, 4):
        pygame.draw.rect(s, (150, 96, 52), (2, y, 12, 3))
        pygame.draw.line(s, (96, 58, 30), (2, y + 2), (13, y + 2))
    pygame.draw.line(s, (96, 58, 30), (1, 0), (1, 15))
    pygame.draw.line(s, (96, 58, 30), (14, 0), (14, 15))
    for y in (1, 9):  # a stray leaf on the planks
        s.set_at((5 + y // 3, y), FALLEN[y % 4])
    return s


def manor_tile(r, c, grid, seed):
    """The spooky old manor: shingled roof on the top row, then purple clapboard
    walls with glowing windows."""
    rnd = random.Random(seed * 17 + 2)
    s = pygame.Surface((TILE, TILE))
    roof = r == 0 or grid[r - 1][c] not in "#G"
    if roof:
        s.fill(C["roof"])
        for y in range(0, 16, 4):  # rows of shingles
            pygame.draw.line(s, C["roof_d"], (0, y + 3), (15, y + 3))
            off = 0 if (y // 4) % 2 else 2
            for x in range(off, 16, 4):
                s.set_at((x, y + 1), C["roof_l"])
                s.set_at((x, y + 2), C["roof_d"])
        if (c * 7 + r) % 5 == 0:  # crooked chimney
            pygame.draw.rect(s, (110, 60, 50), (5, 0, 5, 7))
            pygame.draw.rect(s, (80, 40, 40), (5, 0, 5, 1))
        return s
    s.fill(C["wall"])
    for y in range(1, 16, 3):  # clapboard siding
        pygame.draw.line(s, C["wall_d"], (0, y), (15, y))
        pygame.draw.line(s, C["wall_l"], (0, y + 1), (15, y + 1))
    if (c + r * 3) % 3 != 1:  # glowing window with a cross frame
        pygame.draw.rect(s, C["ink"], (3, 3, 10, 10))
        pygame.draw.rect(s, C["window"], (4, 4, 8, 8))
        pygame.draw.rect(s, C["window_l"], (4, 4, 3, 3))
        pygame.draw.line(s, C["ink"], (8, 4), (8, 11))
        pygame.draw.line(s, C["ink"], (4, 8), (11, 8))
        if rnd.random() < 0.3:  # a tiny bat silhouette in the window
            for dx, dy in ((5, 6), (6, 5), (9, 5), (10, 6), (7, 6), (8, 6)):
                s.set_at((dx, dy), C["ink"])
    for _ in range(3):  # cobwebby cracks
        x = rnd.randrange(16)
        s.set_at((x, rnd.randrange(16)), C["wall_d"])
    return s


def gate_tile(open_, t=0.0):
    """The manor's big front door."""
    s = manor_tile(1, 0, ["#", "#"], 99)
    s.fill(C["wall"], (2, 1, 12, 15))
    pygame.draw.rect(s, C["ink"], (3, 3, 10, 13))
    pygame.draw.circle(s, C["ink"], (8, 5), 5)
    if open_:
        glow = int(190 + 60 * math.sin(t * 6))
        pygame.draw.rect(s, (255, glow, 70), (4, 5, 8, 11))
        pygame.draw.circle(s, (255, glow, 70), (8, 5), 4)
        pygame.draw.rect(s, (255, 250, 210), (6, 7, 4, 9))
    else:
        pygame.draw.rect(s, (120, 70, 40), (4, 5, 8, 11))
        pygame.draw.circle(s, (120, 70, 40), (8, 5), 4)
        pygame.draw.line(s, (80, 45, 25), (8, 2), (8, 15))
        pygame.draw.rect(s, PAL["Y"], (6, 9, 1, 2))   # knockers
        pygame.draw.rect(s, PAL["Y"], (9, 9, 1, 2))
    # little jack-o'-lantern over the door
    pygame.draw.rect(s, C["pumpkin"], (6, 0, 4, 2))
    s.set_at((7, 0), C["glow"])
    return s


def corn_tile(seed):
    """Tall dry cornstalks for the corn maze."""
    rnd = random.Random(seed * 5 + 3)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["dirt"])
    for x in (1, 5, 9, 13):
        x += rnd.randint(-1, 1)
        top = rnd.randrange(0, 3)
        pygame.draw.line(s, C["corn_d"], (x + 1, top), (x + 1, 15))
        pygame.draw.line(s, C["corn"], (x, top), (x, 15))
        for y in range(top + 3, 14, 4):  # drooping leaves
            side = 1 if (y + x) % 8 < 4 else -1
            pygame.draw.line(s, C["corn_l"], (x, y), (x + 3 * side, y + 2))
        if rnd.random() < 0.5:  # an ear of corn
            y = rnd.randrange(5, 10)
            pygame.draw.rect(s, (255, 214, 60), (x + 1, y, 2, 3))
            s.set_at((x + 1, y + 3), C["corn_g"])
    return s


def _pumpkin(s, x, y, w, h, face=False):
    pygame.draw.ellipse(s, C["shade"], (x + 1, y + h - 2, w + 1, 4))
    pygame.draw.ellipse(s, C["pumpkin_d"], (x, y, w, h))
    pygame.draw.ellipse(s, C["pumpkin"], (x + 1, y, w - 2, h - 1))
    pygame.draw.line(s, C["pumpkin_d"], (x + w // 2, y + 1), (x + w // 2, y + h - 2))
    pygame.draw.line(s, C["pumpkin_d"], (x + w // 4, y + 2), (x + w // 4, y + h - 3))
    pygame.draw.line(s, C["pumpkin_d"], (x + 3 * w // 4, y + 2), (x + 3 * w // 4, y + h - 3))
    s.set_at((x + 2, y + 2), C["pumpkin_l"])
    pygame.draw.rect(s, C["stem"], (x + w // 2 - 1, y - 2, 2, 3))
    if face:  # carved, glowing face
        g, k = C["glow"], C["ink"]
        for ex in (x + w // 2 - 4, x + w // 2 + 2):
            pygame.draw.polygon(s, k, [(ex, y + 5), (ex + 2, y + 3), (ex + 3, y + 5)])
            s.set_at((ex + 1, y + 4), g)
        my = y + h - 5
        pygame.draw.rect(s, k, (x + 3, my, w - 6, 2))
        pygame.draw.line(s, g, (x + 4, my), (x + w - 5, my))
        for tx in range(x + 4, x + w - 4, 2):  # jagged teeth
            s.set_at((tx, my + 1), C["pumpkin"])


def pumpkin_tile(seed, base=None):
    rnd = random.Random(seed * 11 + 7)
    s = (base or grass_tile)(seed)
    pygame.draw.line(s, C["stem"], (0, 12), (15, 10))  # vine
    s.set_at((4, 11), (110, 140, 60))
    w = rnd.choice((10, 12))
    _pumpkin(s, (16 - w) // 2 + rnd.randint(-1, 1), 5 + rnd.randint(0, 2), w, 8)
    if rnd.random() < 0.4:  # a little gourd alongside
        pygame.draw.circle(s, (250, 220, 120), (13, 13), 2)
    return s


def jack_tile(seed, base=None):
    s = (base or grass_tile)(seed)
    _pumpkin(s, 2, 5, 12, 10, face=True)
    return s


def hay_tile(seed):
    rnd = random.Random(seed * 19 + 4)
    s = grass_tile(seed)
    pygame.draw.rect(s, C["shade"], (3, 13, 13, 3))
    pygame.draw.rect(s, C["hay_d"], (1, 3, 14, 11))
    pygame.draw.rect(s, C["hay"], (1, 3, 14, 9))
    pygame.draw.rect(s, C["hay_l"], (1, 3, 14, 2))
    for _ in range(14):  # straw texture
        x, y = rnd.randrange(1, 15), rnd.randrange(5, 12)
        s.set_at((x, y), C["hay_d"] if rnd.random() < 0.6 else C["hay_l"])
    pygame.draw.line(s, (150, 60, 40), (5, 3), (5, 13))  # twine
    pygame.draw.line(s, (150, 60, 40), (10, 3), (10, 13))
    for _ in range(3):  # stray straws
        x = rnd.randrange(0, 16)
        s.set_at((x, 14), C["hay_l"])
    return s


def fence_tile(r, c, grid, seed):
    s = grass_tile(seed)
    wood, dark = C["fence"], C["fence_d"]

    def fence(rr, cc):
        return 0 <= rr < len(grid) and 0 <= cc < len(grid[0]) and grid[rr][cc] == "F"

    horiz = fence(r, c - 1) or fence(r, c + 1) or not (fence(r - 1, c) or fence(r + 1, c))
    vert = fence(r - 1, c) or fence(r + 1, c)
    if horiz:
        x0 = 0 if fence(r, c - 1) else 6
        x1 = 15 if fence(r, c + 1) else 9
        for y in (5, 10):
            pygame.draw.rect(s, dark, (x0, y + 1, x1 - x0 + 1, 2))
            pygame.draw.rect(s, wood, (x0, y, x1 - x0 + 1, 2))
    if vert:
        y0 = 0 if fence(r - 1, c) else 4
        y1 = 15 if fence(r + 1, c) else 13
        pygame.draw.rect(s, dark, (8, y0, 2, y1 - y0 + 1))
        pygame.draw.rect(s, wood, (7, y0, 2, y1 - y0 + 1))
    pygame.draw.rect(s, dark, (6, 2, 4, 13))  # post
    pygame.draw.rect(s, wood, (6, 2, 3, 12))
    s.set_at((6, 2), C["hay_l"])
    return s


def scarecrow_tile(seed, base=None):
    s = (base or grass_tile)(seed)
    pygame.draw.ellipse(s, C["shade"], (4, 13, 10, 3))
    pygame.draw.rect(s, C["fence_d"], (7, 6, 2, 10))       # pole
    pygame.draw.rect(s, C["fence_d"], (1, 7, 14, 2))       # arms
    pygame.draw.rect(s, (60, 110, 190), (5, 7, 6, 5))      # patched blue shirt
    s.set_at((6, 9), (220, 60, 50))
    s.set_at((7, 10), (220, 60, 50))
    for x in (1, 14):                                      # straw hands
        s.set_at((x, 9), C["hay"])
    pygame.draw.circle(s, (238, 214, 160), (8, 4), 3)      # sack head
    s.set_at((7, 4), C["ink"])
    s.set_at((9, 4), C["ink"])
    pygame.draw.line(s, C["ink"], (7, 6), (9, 6))
    pygame.draw.rect(s, (130, 90, 40), (4, 1, 9, 1))       # straw hat
    pygame.draw.rect(s, (160, 115, 55), (6, 0, 5, 2))
    pygame.draw.rect(s, (25, 20, 45), (13, 2, 2, 1))        # crow friend
    s.set_at((15, 2), (255, 180, 0))
    return s


def grave_ground_tile(seed):
    """Dull, trampled graveyard grass with a few dead leaves."""
    rnd = random.Random(seed * 3 + 5)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["grave"])
    for _ in range(7):
        x, y = rnd.randrange(16), rnd.randrange(15)
        s.set_at((x, y), C["grave_l"])
        s.set_at((x, y + 1), C["grave_d"])
    _leaves(s, rnd, 2)
    return s


def tombstone_tile(seed):
    """A weathered headstone, cross or obelisk (solid)."""
    rnd = random.Random(seed * 7 + 2)
    s = grave_ground_tile(seed)
    t, tl, td = C["tomb"], C["tomb_l"], C["tomb_d"]
    pygame.draw.ellipse(s, C["grave_d"], (2, 12, 13, 4))
    kind = rnd.randrange(3)
    if kind == 0:  # rounded headstone with R.I.P.
        pygame.draw.rect(s, td, (4, 6, 9, 9))
        pygame.draw.rect(s, t, (4, 6, 8, 8))
        pygame.draw.circle(s, t, (8, 6), 4)
        pygame.draw.line(s, tl, (5, 4), (7, 3))
        for x in (6, 8, 10):
            pygame.draw.line(s, td, (x, 7), (x, 9))
        pygame.draw.line(s, td, (6, 11), (10, 11))
    elif kind == 1:  # stone cross
        pygame.draw.rect(s, td, (7, 2, 3, 13))
        pygame.draw.rect(s, t, (7, 2, 2, 12))
        pygame.draw.rect(s, td, (4, 5, 9, 3))
        pygame.draw.rect(s, t, (4, 5, 8, 2))
        s.set_at((7, 2), tl)
    else:  # pointed obelisk
        pygame.draw.polygon(s, td, [(8, 1), (12, 5), (12, 14), (5, 14), (5, 5)])
        pygame.draw.polygon(s, t, [(8, 1), (11, 5), (11, 13), (5, 13), (5, 5)])
        pygame.draw.line(s, tl, (6, 5), (6, 12))
    if rnd.random() < 0.5:  # moss and a fresh flower
        s.set_at((rnd.randrange(5, 11), rnd.randrange(8, 13)), (90, 140, 70))
        s.set_at((rnd.randrange(3, 13), 14), (220, 60, 90))
    return s


def iron_fence_tile(r, c, grid, seed):
    """Spiked wrought-iron graveyard fence that joins up with its neighbors (solid)."""
    s = grave_ground_tile(seed)
    k, kl = C["iron"], C["iron_l"]

    def iron(rr, cc):
        return 0 <= rr < len(grid) and 0 <= cc < len(grid[0]) and grid[rr][cc] == "I"

    vert = iron(r - 1, c) or iron(r + 1, c)
    horiz = iron(r, c - 1) or iron(r, c + 1) or not vert
    if horiz:
        x0 = 0 if iron(r, c - 1) else 4
        x1 = 15 if iron(r, c + 1) else 11
        for y in (6, 12):
            pygame.draw.line(s, k, (x0, y), (x1, y))
        for x in range(x0 + 1, x1 + 1, 3):  # pickets with spear tips
            pygame.draw.line(s, k, (x, 3), (x, 14))
            s.set_at((x, 2), kl)
            s.set_at((x - 1, 3), k)
            s.set_at((x + 1, 3), k)
    if vert:
        y0 = 0 if iron(r - 1, c) else 3
        y1 = 15 if iron(r + 1, c) else 14
        pygame.draw.line(s, k, (7, y0), (7, y1))
        pygame.draw.line(s, k, (9, y0), (9, y1))
        for y in range(y0 + 2, y1, 4):
            pygame.draw.line(s, k, (6, y), (10, y))
        s.set_at((8, max(0, y0)), kl)
    pygame.draw.rect(s, k, (6, 1, 4, 14), 1)  # post
    s.set_at((7, 0), kl)
    return s


def dead_tree_tile(seed):
    """A bare, twisted old tree (solid)."""
    rnd = random.Random(seed * 5 + 13)
    s = grave_ground_tile(seed)
    bark, bark_l = (58, 44, 52), (96, 78, 84)
    pygame.draw.ellipse(s, C["grave_d"], (3, 12, 11, 4))
    pygame.draw.line(s, bark, (7, 15), (8, 4), 3)
    pygame.draw.line(s, bark_l, (7, 14), (7, 6))
    for (x0, y0), (x1, y1) in (((8, 8), (2, 3)), ((8, 6), (14, 1)), ((8, 10), (13, 7)), ((8, 5), (6, 0))):
        x1 += rnd.randint(-1, 1)
        y1 += rnd.randint(-1, 1)
        pygame.draw.line(s, bark, (x0, y0), (x1, y1))
        s.set_at((x1, y1 - 1), bark)
    if rnd.random() < 0.3:  # a crow on a branch
        pygame.draw.rect(s, C["ink"], (11, 5, 3, 2))
        s.set_at((12, 4), C["ink"])
        s.set_at((13, 4), (255, 200, 40))
    return s


def vine_soil_tile(seed):
    """Tilled pumpkin-patch soil with curling vines and leaves."""
    rnd = random.Random(seed * 9 + 4)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["soil"])
    for y in (3, 11):  # furrows
        pygame.draw.line(s, C["soil_d"], (0, y), (15, y))
        pygame.draw.line(s, C["soil_l"], (0, y + 1), (15, y + 1))
    for _ in range(5):
        s.set_at((rnd.randrange(16), rnd.randrange(16)), C["soil_l"])
    y = rnd.randrange(5, 10)
    for x in range(16):  # a wavy vine
        vy = y + int(round(math.sin(x * 0.8 + seed) * 1.5))
        s.set_at((x, vy), C["vine"])
        if x % 5 == 2:
            pygame.draw.rect(s, C["vine"], (x, vy - 2, 3, 2))
            s.set_at((x + 1, vy - 2), C["vine_l"])
    return s


def giant_pumpkin_tile(seed):
    """A prize-winning giant pumpkin with a blue ribbon (solid)."""
    s = vine_soil_tile(seed)
    _pumpkin(s, 0, 3, 16, 12)
    pygame.draw.circle(s, (40, 90, 220), (13, 12), 2)
    pygame.draw.line(s, (40, 90, 220), (12, 14), (11, 15))
    pygame.draw.line(s, (40, 90, 220), (14, 14), (15, 15))
    s.set_at((13, 12), PAL["Y"])
    return s


GROUNDS = {";": grave_ground_tile, "v": vine_soil_tile}

def ground_for(r, c, grid):
    """The ground tile most common around (r, c), so a dig site or a lone object
    blends into the graveyard or pumpkin patch instead of sitting on a square of grass."""
    near = [grid[r + dr][c + dc] for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
            if 0 <= r + dr < len(grid) and 0 <= c + dc < len(grid[0])]
    best = max(GROUNDS, key=near.count)
    return GROUNDS[best] if near.count(best) >= 2 else grass_tile


def map_tile(ch, r, c, grid, seed):
    if ch == "T":
        return tree_tile(seed)
    if ch == ",":
        return leafpile_tile(seed)
    if ch == ":":
        return path_tile(seed)
    if ch == "#":
        return manor_tile(r, c, grid, seed)
    if ch == "Z":
        return corn_tile(seed)
    if ch == "P":
        return pumpkin_tile(seed, ground_for(r, c, grid))
    if ch == "J":
        return jack_tile(seed, ground_for(r, c, grid))
    if ch == "H":
        return hay_tile(seed)
    if ch == "F":
        return fence_tile(r, c, grid, seed)
    if ch == "C":
        return scarecrow_tile(seed, ground_for(r, c, grid))
    if ch == ";":
        return grave_ground_tile(seed)
    if ch == "R":
        return tombstone_tile(seed)
    if ch == "I":
        return iron_fence_tile(r, c, grid, seed)
    if ch == "K":
        return dead_tree_tile(seed)
    if ch == "v":
        return vine_soil_tile(seed)
    if ch == "W":
        return giant_pumpkin_tile(seed)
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
    """A trick-or-treat pail stuffed with candy (empty once you've found it)."""
    s = grass_tile(seed)
    k, o, od = C["ink"], C["pumpkin"], C["pumpkin_d"]
    pygame.draw.arc(s, k, (3, 1, 10, 9), 0, math.pi, 1)  # handle
    pygame.draw.rect(s, k, (2, 5, 12, 10))
    pygame.draw.rect(s, od, (3, 6, 10, 8))
    pygame.draw.rect(s, o, (3, 6, 9, 7))
    for x, y in ((5, 8), (9, 8)):  # face
        s.set_at((x, y), k)
        s.set_at((x + 1, y), k)
    pygame.draw.line(s, k, (5, 11), (10, 11))
    if open_:
        pygame.draw.rect(s, (60, 30, 20), (3, 5, 10, 2))
    else:  # candy spilling over the top
        for x, col in ((3, (255, 80, 200)), (5, (255, 240, 240)), (7, (120, 220, 90)),
                       (9, (255, 222, 0)), (11, (190, 100, 255))):
            pygame.draw.rect(s, col, (x, 3, 2, 3))
        s.set_at((6, 3), (255, 60, 60))
    return s


AUTUMN_LEAVES = [
    {"outline": d, "dd": d, "d": m, "mid": l, "l": h, "vine": (130, 80, 40),
     "flowers": [(220, 30, 40), (255, 222, 0)]}
    for d, m, l, h in CROWNS
]


def canopy(cells, seed):
    """Colorful fall treetops: orange, red, gold and russet clumps."""
    pals = [dict(p, outline=tuple(v * 2 // 3 for v in p["dd"])) for p in AUTUMN_LEAVES]
    return art.canopy(cells, seed, pals, shadow=SHADOW)


def backdrop(surf, t=0, seed=4):
    """Fill the whole low-res surface with an autumn wood (for menus)."""
    rnd = random.Random(seed)
    w, h = surf.get_size()
    for ty in range(0, h, TILE):
        for tx in range(0, w, TILE):
            r = rnd.random()
            if r < 0.5:
                tile = tree_tile(tx * 31 + ty)
            elif r < 0.6:
                tile = pumpkin_tile(tx + ty * 3)
            elif r < 0.65:
                tile = jack_tile(tx + ty)
            elif r < 0.8:
                tile = leafpile_tile(tx + ty * 7)
            else:
                tile = grass_tile(tx * 3 + ty)
            surf.blit(tile, (tx, ty))


# --------------------------------------------------------------- sprites
# Professor Hoot: a wise owl in a witch's hat.
OWL = [
    ".....pP.......",
    "....pPPP......",
    "....pPPPP.....",
    "...yYYYYYy....",
    ".ppPPPPPPPPpp.",
    ".nNNNNNNNNNNn.",
    "nNTTTNNNNTTTNn",
    "NTWWWTNNTWWWTN",
    "NTWKWTOOTWKWTN",
    "NTWWWTNOTWWWTN",
    "NNTTTNNNNTTTNN",
    "nNNtTtNNtTtNNn",
    ".NNTtTtTtTtNN.",
    ".nNNTTTTTTNNn.",
    "..nNNNNNNNNn..",
    "...O.O..O.O...",
]

GHOST = [
    "..WWWW..",
    ".WWWWWW.",
    "WWKWWKWW",
    "WWKWWKWW",
    "WMWWWWMW",
    "WWWKKWWW",
    "WWWWWWWW",
    "WWWWWWWL",
    "WLWWLWWL",
    "L.WL.WL.",
]

MAPLE = [
    "....R....",
    "...ROR...",
    "R.RROOR.R",
    "RROOOOOOR",
    ".ROOYOOR.",
    "..ROOOR..",
    ".RROOORR.",
    "....n....",
    "....n....",
]

RELIC_ROWS = {
    "acorn": [
        ".....n.....",
        "....nn.....",
        "..nNNNNNn..",
        ".nNnNnNnNn.",
        ".NNNNNNNNNn",
        "..YYYYYYYy.",
        "..YWYYYYYy.",
        "..YYYYYYyy.",
        "...YYYYYy..",
        "....YYyy...",
        ".....yy....",
    ],
    "candycorn": [
        ".....W.....",
        "....WWW....",
        "....WWW....",
        "...OOOOO...",
        "...OOOOO...",
        "..OOOOOOO..",
        "..YYYYYYY..",
        ".YYYYYYYYY.",
        ".YYYYYYYYy.",
        "..yyyyyyy..",
    ],
    "hat": [
        "........pp.",
        ".......pP..",
        "......pPP..",
        ".....pPPP..",
        "....pPPPPp.",
        "....PPPPPp.",
        "...YYYYYYy.",
        "...pPPPPPp.",
        "ppPPPPPPPPpp",
        ".pppppppppp.",
    ],
    "cat": [
        ".K.....K...",
        ".KK...KK...",
        ".KKKKKKK...",
        ".KGKKKGK...",
        ".KKKMKKK...",
        "..KKKKK....",
        "..KKKKKK..K",
        ".KKDKKKKK.K",
        ".KKDKKKKKKK",
        ".KKKKKKKK..",
        "..K.K.K.K..",
    ],
    "quilt": [
        "OOYYRRNNOO",
        "OOYYRRNNOO",
        "RRNNOOYYRR",
        "RRNNOOYYRR",
        "YYOORRNNYY",
        "YYOORRNNYY",
        "NNRRYYOONN",
        "NNRRYYOONN",
        "OOYYNNRROO",
        "OOYYNNRROO",
    ],
    "apple": [
        ".....n.g...",
        ".....nGg...",
        "..RRRnRRR..",
        ".RWRRRRRRr.",
        "RWRRRRRRRRr",
        "RRRRRRRRRRr",
        "RRRRRRRRRrr",
        ".RRRRRRRrr.",
        ".rRRRRRRrr.",
        "..rr.rrr...",
    ],
    "moon": [
        "...YYYYY...",
        ".YYYYYYYyy.",
        ".YWYYYYyYy.",
        "YYYYYYYYYYy",
        "YYKYYYYYKYy",
        "YYKKKKKKKyy",
        "YYYKKKKKyYy",
        "YYYYYKYYYyy",
        ".YyYYYYYYy.",
        ".yYYYYYyyy.",
        "...yyyyy...",
    ],
    "jack": [
        ".....gg....",
        "....gn.....",
        "..OOOnOOO..",
        ".OOOOOOOOO.",
        "OOKYOOOKYOO",
        "OOOOOKOOOOO",
        "OyOOOOOOOyO",
        "OOKYKYKYKOO",
        ".OOKKKKKOO.",
        "..OOOOOOO..",
    ],
    "broom": [
        "n..........",
        ".n.........",
        "..n........",
        "...n.......",
        "....n......",
        ".....N.....",
        "......NR...",
        ".....TTRT..",
        "....TtTTtT.",
        "...TtTTtTTt",
        "...tTtTTtTt",
    ],
    "candle": [
        ".....Y.....",
        "....YOY....",
        "....YOY....",
        ".....n.....",
        "....WWWL...",
        "....WWWL...",
        "...WWWWWL..",
        "....WWWL...",
        "....WWWL...",
        "....WWWL...",
        "..yYYYYYYy.",
        "...yyyyyy..",
    ],
    "cauldron": [
        "..G..G.G...",
        "...GgG..G..",
        ".GGGGGGGGG.",
        "KDDDDDDDDDK",
        ".KKKKKKKKK.",
        "KKDKKKKKKKK",
        "KDKKKKKKKKK",
        "KKKKKKKKKKK",
        ".KKKKKKKKK.",
        "..K.....K..",
    ],
    "maplecrown": [
        "R....O....R",
        "RR..OYO..RR",
        "RRR.OOO.RRR",
        "YRYYYYYYYRY",
        "YyOYyRyYOyY",
        "YYYYYYYYYYY",
        "yyyyyyyyyyy",
    ],
}

RELIC_ROWS["watch"] = [
    "....LL....",
    "...L..L...",
    "..LLLLLL..",
    ".LWWWWWWL.",
    "LWWWKWWWWL",
    "LWWWKWWWWL",
    "LWWWKKKWWL",
    "LWWWWWWWWL",
    ".LWWWWWWL.",
    "..LLLLLL..",
]
RELIC_ROWS["spellbook"] = [
    ".pppppppppK",
    "pPPPPYPPPpW",
    "pPPPYYYPPpW",
    "pPYYYYYYYpW",
    "pPPYYYYYPpW",
    "pPPYYPYYPpW",
    "pPYPPPPPYpW",
    "pPPPPPPPPpW",
    ".pppppppppK",
]
RELIC_ROWS["lantern"] = [
    "....KK....",
    "...K..K...",
    "..LLLLLL..",
    ".LOYYYYOL.",
    ".LYWYYYYL.",
    ".LYYOOYYL.",
    ".LYYYYYYL.",
    ".LOYYYYOL.",
    "..LLLLLL..",
    "...LLLL...",
]
RELIC_ROWS["key"] = [
    ".yYYy.......",
    "Y.WyY.......",
    "Y...YYYYYYYY",
    "Y...yyyyyyYy",
    ".yYYy...Yy.Y",
    "........y...",
]
CHALLENGE_RELICS = [("watch", "Silver Pocket Watch"), ("spellbook", "Enchanted Spellbook")]

RELICS = [  # (key, name, topic)
    ("acorn", "Golden Acorn", "division"),
    ("candycorn", "Giant Candy Corn", "division"),
    ("hat", "Witch's Pointy Hat", "perimeter"),
    ("cat", "Black Cat Charm", "perimeter"),
    ("quilt", "Harvest Patchwork Quilt", "area"),
    ("apple", "Ruby Red Apple", "area"),
    ("moon", "Harvest Moon Medallion", "radius"),
    ("jack", "Grinning Jack-o'-Lantern", "radius"),
    ("broom", "Witch's Broomstick", "units"),
    ("candle", "Spooky Tall Candle", "units"),
    ("cauldron", "Bubbling Cauldron", "equations"),
    ("maplecrown", "Maple Leaf Crown", "equations"),
    ("lantern", "Haunted Lantern", "factors"),
    ("key", "Golden Skeleton Key", "factors"),
]
