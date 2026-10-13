"""Blocky pixel art, all generated in code. Tiles are 16x16 at low resolution."""
import math
import random

import pygame

TILE = 16

# Super-bright palette for sprites (one letter per color).
PAL = {
    "K": (25, 20, 45), "W": (255, 255, 255), "Y": (255, 222, 0), "y": (235, 150, 0),
    "G": (40, 235, 140), "g": (0, 165, 105), "R": (255, 55, 85), "r": (185, 20, 65),
    "B": (60, 150, 255), "b": (30, 85, 210), "P": (185, 95, 255), "p": (115, 45, 205),
    "O": (255, 150, 30), "N": (165, 98, 42), "n": (105, 60, 30), "T": (240, 200, 125),
    "t": (195, 150, 80), "S": (255, 205, 160), "s": (225, 155, 115), "C": (70, 240, 255),
    "M": (255, 85, 205), "L": (210, 210, 240), "D": (130, 130, 178),
}

C = {
    "grass": (70, 225, 85), "grass_l": (140, 252, 105), "grass_d": (35, 180, 75),
    "leaf_dd": (5, 105, 70), "leaf_d": (15, 145, 75), "leaf": (30, 200, 85), "leaf_l": (160, 250, 70),
    "trunk": (140, 80, 35),
    "water": (25, 150, 255), "water_l": (140, 230, 255), "water_d": (20, 100, 225),
    "path": (255, 215, 120), "path_d": (225, 170, 80), "path_l": (255, 240, 180),
    "stone": (175, 175, 215), "stone_d": (110, 105, 160), "stone_l": (225, 225, 250),
    "moss": (60, 225, 110), "dirt": (190, 112, 55), "dirt_d": (125, 65, 32),
    "ink": (25, 20, 45), "gold": (255, 222, 0), "white": (255, 255, 255),
    "parch": (255, 240, 195), "parch_d": (225, 195, 135),
}

# Topic colors (dig-site X marks, flags, banners)
TOPIC_COLOR = {
    "division": (255, 222, 0),
    "perimeter": (255, 55, 85),
    "area": (40, 160, 255),
    "radius": (200, 90, 255),
    "units": (255, 150, 30),
    "equations": (255, 85, 205),
    None: (255, 255, 255),
}


def sprite(rows, outline=True):
    """Build a Surface from a list of palette strings, with a dark 1px outline."""
    h, w = len(rows), max(len(r) for r in rows)
    pad = 1 if outline else 0
    s = pygame.Surface((w + 2 * pad, h + 2 * pad), pygame.SRCALPHA)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                s.set_at((x + pad, y + pad), PAL[ch])
    if outline:
        mask = pygame.mask.from_surface(s)
        ink = PAL["K"]
        for y in range(s.get_height()):
            for x in range(s.get_width()):
                if mask.get_at((x, y)):
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < s.get_width() and 0 <= ny < s.get_height() and mask.get_at((nx, ny)):
                        s.set_at((x, y), ink)
                        break
    return s


# ------------------------------------------------------------------ player
_PLAYER_TOP = [
    "....nnnn....",
    "...nNNNNn...",
    "...nRRRRn...",
    ".nnnnnnnnnn.",
    "...SSSSSS...",
    "...SSSKSK...",
    "...SSSSSS...",
    "....SsSS....",
    "..TTTRRTTT..",
    ".TTTTRTTTTT.",
    ".S.TTtTTT.S.",
    "...TTtTTT...",
    "...nnYnnn...",
]
PLAYER_FRAMES = [
    _PLAYER_TOP + ["...tt..tt...", "...nn..nn...", "..nnn..nnn.."],
    _PLAYER_TOP + ["...tt.tt....", "..nn...nn...", ".nnn....nnn."],
]

TOUCAN = [
    "....KKK.........",
    "...KKKKK........",
    "..KKWWKKOOOOO...",
    "..KKWKKOOOOOYY..",
    "..KKKKKYYYYYYYYR",
    "..KWWWKKYYYYRRR.",
    "..KWWWWK.RRRR...",
    "..KYWWWK........",
    "..KKWWWKK.......",
    "...KKKKKKK......",
    "....KKKKKKK.....",
    ".....O..O.......",
    "....OO.OO.......",
]

RELIC_ROWS = {
    "coins": [
        "............",
        "....YYYY....",
        "...YWYYYy...",
        "...YYyyYy...",
        "....yyyy....",
        ".YYYY..YYYY.",
        "YWYYYyYWYYYy",
        "YYyyYyYYyyYy",
        ".yyyy..yyyy.",
        "...YYYYYY...",
        "..YWYYYYYy..",
        "...yyyyyy...",
    ],
    "idol": [
        "..gg....gg..",
        ".gGGg..gGGg.",
        ".gGGGGGGGGg.",
        "..GGGGGGGG..",
        "..GWKGGWKG..",
        "..GGGGGGGG..",
        "...GTTTTG...",
        "...GTKKTG...",
        "...GTTTTG...",
        "....GGGG....",
        "...gGYYGg...",
        "..gggggggg..",
    ],
    "sun": [
        "Y....Y....Y",
        ".Y...Y...Y.",
        "..YOOOOOY..",
        "..OYYYYYO..",
        "YYOYKYKYOYY",
        "..OYYYYYO..",
        "..OYRRRYO..",
        "..OYYYYYO..",
        "..YOOOOOY..",
        ".Y...Y...Y.",
        "Y....Y....Y",
    ],
    "wheel": [
        "...LLLLL...",
        ".LLDDDDDLL.",
        ".LDLLLLLDL.",
        "LDLLDLDLLDL",
        "LDLLLDLLLDL",
        "LDLDDKDDLDL",
        "LDLLLDLLLDL",
        "LDLLDLDLLDL",
        ".LDLLLLLDL.",
        ".LLDDDDDLL.",
        "...LLLLL...",
    ],
    "map": [
        ".TTTTTTTTTt.",
        "TtTTTTTTTTtt",
        ".tTRTTTGGTt.",
        "..TTRTGGGTt.",
        "..TTTRTTGTt.",
        "..TBBTRTTTt.",
        "..TBBBTRKRt.",
        "..TTBTTTKTt.",
        "..TTTTTKRKt.",
        ".TTTTTTTTTt.",
        "TtTTTTTTTTtt",
    ],
    "scarab": [
        "..K....K..",
        "...K..K...",
        "...RRRR...",
        "..RWRRrR..",
        ".RRRRRRrR.",
        "KRRRrRRrRK",
        ".RRRrRRrR.",
        "KRrRrRRrRK",
        "..RRrrRR..",
        "...rrrr...",
    ],
    "mosaic": [
        "BBCCMMYYGG",
        "BBCCMMYYGG",
        "GGBBCCMMYY",
        "GGBBCCMMYY",
        "YYGGBBCCMM",
        "YYGGBBCCMM",
        "MMYYGGBBCC",
        "MMYYGGBBCC",
        "CCMMYYGGBB",
        "CCMMYYGGBB",
    ],
    "emerald": [
        "...GGGGG...",
        "..GWGGGGg..",
        ".GWGGGGGGg.",
        "GGGGGGGGGgg",
        ".gGGGGGGGg.",
        "..gGGGGGg..",
        "...gGGGg...",
        "....gGg....",
        ".....g.....",
    ],
}

RELIC_ROWS["ruler"] = [
    "YYYYYYYYYYYY",
    "YKYKYKKYKYKY",
    "YKYKYYYYKYKY",
    "YYYYYYYYYYYY",
    "yyyyyyyyyyyy",
]
RELIC_ROWS["compass"] = [
    "...yYYYy...",
    "..YyyyyyY..",
    ".YyWWWWWyY.",
    "YyWWWRWWWyY",
    "YyWWWRWWWyY",
    "YyWWWKWWWyY",
    "YyWWWBWWWyY",
    "YyWWWBWWWyY",
    ".YyWWWWWyY.",
    "..YyyyyyY..",
    "...yYYYy...",
]

RELIC_ROWS["scales"] = [
    ".....YY.....",
    "yYYYYYYYYYYy",
    "Y....yy....Y",
    "Y....yy....Y",
    "MYYM.yy.CYYC",
    ".MM..yy..CC.",
    ".....yy.....",
    "....yYYy....",
    "...yYYYYy...",
]
RELIC_ROWS["crown"] = [
    "Y....Y....Y",
    "YY..YWY..YY",
    "YYY.YRY.YYY",
    "YWYYYYYYYYY",
    "YyMYyGyYMyY",
    "YYYYYYYYYYY",
    "yyyyyyyyyyy",
]

RELICS = [  # (key, name, topic)
    ("coins", "Golden Coins", "division"),
    ("idol", "Jade Monkey Idol", "division"),
    ("map", "Ancient Treasure Map", "perimeter"),
    ("scarab", "Ruby Scarab", "perimeter"),
    ("mosaic", "Rainbow Mosaic", "area"),
    ("emerald", "Giant Emerald", "area"),
    ("sun", "Sun Medallion", "radius"),
    ("wheel", "Stone Calendar Wheel", "radius"),
    ("ruler", "Golden Ruler", "units"),
    ("compass", "Brass Compass", "units"),
    ("scales", "Golden Balance Scales", "equations"),
    ("crown", "Jungle King's Crown", "equations"),
]


# ------------------------------------------------------------------- tiles
def grass_tile(seed):
    rnd = random.Random(seed)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["grass"])
    for _ in range(9):
        x, y = rnd.randrange(16), rnd.randrange(15)
        s.set_at((x, y), C["grass_l"])
        s.set_at((x, y + 1), C["grass_d"])
    return s


def flower_tile(seed):
    rnd = random.Random(seed * 7 + 1)
    s = grass_tile(seed)
    for _ in range(3):
        x, y = rnd.randrange(2, 14), rnd.randrange(2, 14)
        petal = rnd.choice([(255, 80, 200), (255, 120, 40), (190, 100, 255), (255, 60, 90)])
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            s.set_at((x + dx, y + dy), petal)
        s.set_at((x, y), (255, 240, 60))
    return s


def tree_tile(seed):
    rnd = random.Random(seed * 13 + 5)
    s = grass_tile(seed)
    pygame.draw.rect(s, C["trunk"], (7, 12, 3, 4))
    pygame.draw.circle(s, C["leaf_dd"], (8, 8), 8)
    pygame.draw.circle(s, C["leaf_d"], (8, 7), 7)
    pygame.draw.circle(s, C["leaf"], (7, 6), 5)
    pygame.draw.circle(s, C["leaf_l"], (5, 4), 2)
    for _ in range(6):
        s.set_at((rnd.randrange(3, 13), rnd.randrange(3, 12)), C["leaf_l"])
    if rnd.random() < 0.45:  # jungle fruit / flowers
        fruit = rnd.choice([(255, 60, 90), (255, 150, 30), (255, 85, 205), (255, 230, 0)])
        for _ in range(2):
            x, y = rnd.randrange(4, 12), rnd.randrange(5, 12)
            pygame.draw.rect(s, fruit, (x, y, 2, 2))
    return s


def water_tile(frame, seed=0):
    s = pygame.Surface((TILE, TILE))
    s.fill(C["water"])
    for y in (2, 7, 12):
        for x in range(16):
            v = (x + frame * 2 + y * 3 + seed * 5) % 10
            if v in (0, 1, 2):
                s.set_at((x, y), C["water_l"])
            elif v == 5:
                s.set_at((x, y + 1), C["water_d"])
    return s


def bridge_tile(frame):
    s = water_tile(frame, 3)
    for y in range(0, 16, 4):
        pygame.draw.rect(s, PAL["N"], (2, y, 12, 3))
        pygame.draw.line(s, PAL["n"], (2, y + 2), (13, y + 2))
    pygame.draw.line(s, PAL["n"], (1, 0), (1, 15))
    pygame.draw.line(s, PAL["n"], (14, 0), (14, 15))
    return s


def path_tile(seed):
    rnd = random.Random(seed * 3 + 11)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["path"])
    for _ in range(6):
        x, y = rnd.randrange(15), rnd.randrange(15)
        s.set_at((x, y), C["path_d"])
        s.set_at((x + 1, y), C["path_l"])
    return s


def ruin_tile(seed):
    rnd = random.Random(seed * 17 + 2)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["stone"])
    for row, y in enumerate((0, 5, 10, 15)):
        pygame.draw.line(s, C["stone_d"], (0, y), (15, y))
        off = 0 if row % 2 else 4
        for x in range(off, 16, 8):
            pygame.draw.line(s, C["stone_d"], (x, y), (x, y + 5))
        pygame.draw.line(s, C["stone_l"], (0, y + 1), (15, y + 1))
    for _ in range(5):  # moss & vines
        x = rnd.randrange(16)
        for y in range(rnd.randrange(1, 6)):
            s.set_at((x, y), C["moss"])
    return s


def gate_tile(open_, t=0.0):
    s = ruin_tile(99)
    pygame.draw.rect(s, PAL["Y"], (3, 3, 10, 13))
    inner = (4, 5, 8, 11)
    if open_:
        glow = int(200 + 55 * math.sin(t * 6))
        pygame.draw.rect(s, (255, glow, 80), inner)
        pygame.draw.rect(s, (255, 255, 220), (6, 7, 4, 9))
    else:
        pygame.draw.rect(s, C["ink"], inner)
        pygame.draw.rect(s, PAL["y"], (7, 9, 2, 2))  # keyhole
    pygame.draw.rect(s, PAL["R"], (7, 1, 2, 2))
    return s


def dig_tile(seed, topic):
    s = grass_tile(seed)
    pygame.draw.ellipse(s, C["dirt_d"], (1, 4, 14, 11))
    pygame.draw.ellipse(s, C["dirt"], (2, 4, 12, 9))
    col = TOPIC_COLOR[topic]
    for i in range(6):  # chunky X
        for dx, dy in ((0, 0), (1, 0)):
            s.set_at((4 + i + dx, 5 + i), col)
            s.set_at((10 - i + dx, 5 + i), col)
    return s


def dug_tile(seed, topic):
    s = grass_tile(seed)
    pygame.draw.ellipse(s, C["dirt"], (1, 5, 14, 10))
    pygame.draw.ellipse(s, C["ink"], (4, 7, 8, 5))
    pygame.draw.line(s, PAL["n"], (12, 1), (12, 9))  # little flag
    pygame.draw.rect(s, TOPIC_COLOR[topic], (8, 1, 4, 3))
    return s


def sparkle(surf, x, y, t, color=(255, 255, 255)):
    """Twinkling 4-point star centered at (x, y)."""
    phase = (math.sin(t) + 1) / 2
    n = 1 + int(phase * 2.99)
    surf.set_at((x, y), color)
    for i in range(1, n + 1):
        for dx, dy in ((i, 0), (-i, 0), (0, i), (0, -i)):
            surf.set_at((x + dx, y + dy), color)


def stone_panel(surf, rect, fill=None, border=None):
    """Chunky beveled panel in low-res pixels."""
    fill = fill or C["stone"]
    border = border or C["stone_d"]
    r = pygame.Rect(rect)
    pygame.draw.rect(surf, C["ink"], r)
    pygame.draw.rect(surf, border, r.inflate(-2, -2))
    pygame.draw.rect(surf, fill, r.inflate(-6, -6))
    pygame.draw.line(surf, C["white"], (r.x + 3, r.y + 3), (r.right - 4, r.y + 3))


def jungle_backdrop(surf, t, seed=4):
    """Fill the whole low-res surface with tiles of dense jungle (for menus)."""
    rnd = random.Random(seed)
    w, h = surf.get_size()
    for ty in range(0, h, TILE):
        for tx in range(0, w, TILE):
            r = rnd.random()
            if r < 0.5:
                tile = tree_tile(tx * 31 + ty)
            elif r < 0.7:
                tile = flower_tile(tx + ty * 7)
            else:
                tile = grass_tile(tx * 3 + ty)
            surf.blit(tile, (tx, ty))
