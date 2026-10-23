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
    "marsh": (70, 150, 120), "marsh_l": (130, 205, 170), "marsh_d": (40, 105, 90),
    "reed": (90, 170, 60), "reed_d": (50, 115, 45), "cattail": (120, 70, 35),
    "flag": (150, 150, 180), "flag_l": (195, 195, 220), "flag_d": (95, 92, 135),
}

# Topic colors (dig-site X marks, flags, banners)
TOPIC_COLOR = {
    "division": (255, 222, 0),
    "perimeter": (255, 55, 85),
    "area": (40, 160, 255),
    "radius": (200, 90, 255),
    "units": (255, 150, 30),
    "equations": (255, 85, 205),
    "factors": (255, 255, 255),
    "remainders": (60, 230, 200),   # bonus Challenge Relic sites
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
# A sassy blue ball: half-lidded side-eye, one raised brow, smirk, purple spiky hair.
_HAIR = ["....P...P...", ".....PP.PP.P", ".....PpPpPP."]
PLAYER_FRAMES = [
    # resting
    ["............"] + _HAIR + [
        "....BBBB....",
        "..BBBBBBBB..",
        ".BCWBBBBKKB.",
        ".BCBBKKBBBB.",
        "BBBBBKKBKKKB",
        "BBBBBWKBWKBB",
        "BBBBBBBBBBBB",
        "BBBBMBBBBKMB",
        ".BBBBBKKKBb.",
        ".bBBBBBBBBb.",
        "..bbBBBBbb..",
        "....bbbb....",
    ],
    # squashed mid-bounce
    ["............"] * 3 + _HAIR + [
        "...BBBBBB...",
        ".BBCWBBBKKB.",
        "BBCBBKKBBBBB",
        "BBBBBKKBKKKB",
        "BBBBBWKBWKBB",
        "BBBBMBBBBKMB",
        "BBBBBBKKKBbB",
        ".bBBBBBBBBb.",
        "..bbbBBbbb..",
        "....bbbb....",
    ],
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
RELIC_ROWS["abacus"] = [
    "nNNNNNNNNNNn",
    "NRRRKKKKKKRN",
    "N..........N",
    "NKKBBBBKKKBN",
    "N..........N",
    "NYYKKKKYYYYN",
    "N..........N",
    "NGGGKKKKKKGN",
    "nNNNNNNNNNNn",
    "n..........n",
]
RELIC_ROWS["necklace"] = [
    "Y..........Y",
    "G..........G",
    "g..........g",
    "Y..........Y",
    ".G........G.",
    ".g........g.",
    "..Y......Y..",
    "...GgYYgG...",
    ".....RR.....",
    "....RWRr....",
    ".....rr.....",
]

# Bonus Challenge Relics (remainder dig sites); not needed to open the temple.
RELIC_ROWS["hourglass"] = [
    "NNNNNNNNN",
    ".nCCCCCn.",
    ".nWCCCCn.",
    "..nCCCn..",
    "...nYn...",
    "...nYn...",
    "..nCYCn..",
    ".nCYYYCn.",
    ".nYYYYYn.",
    "NNNNNNNNN",
]
RELIC_ROWS["diamond"] = [
    "..MMBBCC..",
    ".MWMBBCCG.",
    "MMMBBBCCGG",
    ".MMBBCCGG.",
    "..MBBCCG..",
    "...BBCG...",
    "....BC....",
]
CHALLENGE_RELICS = [("hourglass", "Crystal Hourglass"), ("diamond", "Rainbow Diamond")]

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
    ("abacus", "Golden Abacus", "factors"),
    ("necklace", "Jade Bead Necklace", "factors"),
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


# tree crowns (dark outline, dark, mid, light) and fruit colors, as tree_tile draws them
CROWNS = [(C["leaf_dd"], C["leaf_d"], C["leaf"], C["leaf_l"])]
FRUIT = [(255, 60, 90), (255, 150, 30), (255, 85, 205), (255, 230, 0)]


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


def marsh_tile(seed):
    """Shallow, walkable marsh water with lily pads."""
    rnd = random.Random(seed * 5 + 9)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["marsh"])
    for _ in range(3):  # ripples
        x, y = rnd.randrange(12), rnd.randrange(16)
        pygame.draw.line(s, C["marsh_l"], (x, y), (x + rnd.randrange(2, 5), y))
    for _ in range(6):
        s.set_at((rnd.randrange(16), rnd.randrange(16)), C["marsh_d"])
    if rnd.random() < 0.5:  # lily pad with a notch
        x, y = rnd.randrange(4, 12), rnd.randrange(4, 12)
        pygame.draw.circle(s, C["leaf_d"], (x, y), 3)
        pygame.draw.circle(s, C["leaf"], (x, y - 1), 2)
        pygame.draw.polygon(s, C["marsh"], [(x, y), (x + 3, y - 1), (x + 3, y + 1)])
        if rnd.random() < 0.35:
            s.set_at((x - 1, y - 1), (255, 120, 190))
            s.set_at((x, y - 2), (255, 170, 220))
    return s


def reeds_tile(seed):
    """A clump of reeds and cattails standing in the marsh (solid)."""
    rnd = random.Random(seed * 7 + 3)
    s = marsh_tile(seed)
    for _ in range(7):
        x, top = rnd.randrange(2, 14), rnd.randrange(2, 8)
        lean = rnd.choice((-1, 0, 1))
        pygame.draw.line(s, C["reed_d"], (x + 1, 15), (x + 1 + lean, top + 1))
        pygame.draw.line(s, C["reed"], (x, 15), (x + lean, top))
        if rnd.random() < 0.45:
            pygame.draw.rect(s, C["cattail"], (x + lean, top - 1, 2, 3))
    return s


def flagstone_tile(seed):
    """Old temple paving: worn slabs with moss and grass in the cracks."""
    rnd = random.Random(seed * 3 + 17)
    s = pygame.Surface((TILE, TILE))
    s.fill(C["flag"])
    off = rnd.choice((0, 4))
    for y in (0, 8):
        pygame.draw.line(s, C["flag_d"], (0, y), (15, y))
        pygame.draw.line(s, C["flag_l"], (0, y + 1), (15, y + 1))
        for x in range(off if y else (off + 4) % 8, 16, 8):
            pygame.draw.line(s, C["flag_d"], (x, y), (x, y + 7))
    for _ in range(2):  # cracks
        x, y = rnd.randrange(2, 14), rnd.randrange(2, 14)
        for _ in range(3):
            s.set_at((x, y), C["flag_d"])
            x, y = x + rnd.choice((-1, 0, 1)), y + 1
    for _ in range(rnd.randrange(2, 7)):
        s.set_at((rnd.randrange(16), rnd.randrange(16)), C["moss"])
    return s


def pillar_tile(seed):
    """A broken stone column wrapped in vines (solid)."""
    rnd = random.Random(seed * 11 + 1)
    s = flagstone_tile(seed)
    pygame.draw.ellipse(s, C["flag_d"], (2, 12, 13, 4))
    pygame.draw.rect(s, C["stone_d"], (3, 12, 10, 3))          # plinth
    pygame.draw.rect(s, C["stone"], (3, 12, 10, 2))
    top = rnd.randrange(1, 6)
    pygame.draw.rect(s, C["stone"], (5, top, 6, 12 - top))
    pygame.draw.line(s, C["stone_l"], (5, top), (5, 11))
    pygame.draw.line(s, C["stone_d"], (10, top), (10, 11))
    pygame.draw.line(s, C["stone_d"], (8, top + 1), (8, 11))   # fluting
    for x in range(5, 11):  # jagged broken top
        if rnd.random() < 0.5:
            s.set_at((x, top), C["flag"])
    for _ in range(5):  # vines
        s.set_at((rnd.randrange(5, 11), rnd.randrange(top + 1, 12)), C["moss"])
    return s


def statue_tile(seed):
    """A mossy stone idol head on a plinth (solid)."""
    s = flagstone_tile(seed)
    pygame.draw.ellipse(s, C["flag_d"], (1, 12, 15, 4))
    pygame.draw.rect(s, C["stone_d"], (2, 3, 12, 11))
    pygame.draw.rect(s, C["stone"], (3, 2, 10, 11))
    pygame.draw.rect(s, C["stone_l"], (3, 2, 10, 1))
    for ex in (5, 9):  # eyes
        pygame.draw.rect(s, C["ink"], (ex, 5, 2, 2))
        s.set_at((ex, 5), PAL["Y"])
    pygame.draw.line(s, C["stone_d"], (8, 6), (8, 8))           # nose
    pygame.draw.rect(s, C["stone_d"], (5, 10, 6, 1))            # mouth
    for x, y in ((3, 2), (4, 2), (3, 3), (12, 9), (12, 10), (11, 10)):
        s.set_at((x, y), C["moss"])
    return s


def rubble_tile(seed):
    """Fallen temple stones (solid)."""
    rnd = random.Random(seed * 13 + 7)
    s = flagstone_tile(seed)
    for _ in range(4):
        w, h = rnd.randrange(4, 8), rnd.randrange(3, 6)
        x, y = rnd.randrange(0, 16 - w), rnd.randrange(2, 16 - h)
        pygame.draw.rect(s, C["stone_d"], (x, y + 1, w, h))
        pygame.draw.rect(s, C["stone"], (x, y, w, h - 1))
        pygame.draw.line(s, C["stone_l"], (x, y), (x + w - 1, y))
    if rnd.random() < 0.5:
        s.set_at((rnd.randrange(16), rnd.randrange(16)), C["moss"])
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


def star_mark(s):
    """Stamp a little gold star in the corner of a dig tile: a Challenge Relic site."""
    for x, y in ((2, 0), (1, 1), (2, 1), (3, 1), (0, 2), (1, 2), (2, 2), (3, 2), (4, 2), (1, 3), (3, 3)):
        s.set_at((x + 1, y + 1), PAL["Y"])
    s.set_at((3, 3), PAL["W"])
    return s


def chest_tile(open_, seed):
    s = grass_tile(seed)
    wood, wood_d, gold = PAL["N"], PAL["n"], PAL["Y"]
    if open_:
        pygame.draw.rect(s, C["ink"], (2, 2, 12, 5))           # lid flipped back
        pygame.draw.rect(s, wood_d, (3, 3, 10, 3))
        pygame.draw.rect(s, C["ink"], (2, 6, 12, 9))
        pygame.draw.rect(s, (60, 35, 20), (3, 7, 10, 3))       # empty inside
        pygame.draw.rect(s, wood, (3, 10, 10, 4))
        pygame.draw.rect(s, gold, (3, 10, 10, 1))
    else:
        pygame.draw.rect(s, C["ink"], (2, 4, 12, 11))
        pygame.draw.rect(s, wood, (3, 5, 10, 9))
        pygame.draw.rect(s, wood_d, (3, 9, 10, 1))             # lid seam
        pygame.draw.rect(s, gold, (3, 5, 10, 1))
        pygame.draw.rect(s, gold, (3, 5, 1, 9))
        pygame.draw.rect(s, gold, (12, 5, 1, 9))
        pygame.draw.rect(s, gold, (7, 8, 2, 3))                # lock
        s.set_at((7, 9), C["ink"])
    return s


GROUNDS = {"m": marsh_tile, "f": flagstone_tile}

def ground_for(r, c, grid):
    """The ground tile most common around (r, c), so a dig site or a lone object
    blends into the marsh or temple floor instead of sitting on a square of grass."""
    near = [grid[r + dr][c + dc] for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
            if 0 <= r + dr < len(grid) and 0 <= c + dc < len(grid[0])]
    best = max(GROUNDS, key=near.count)
    return GROUNDS[best] if near.count(best) >= 2 else grass_tile


def map_tile(ch, r, c, grid, seed):
    """Static ground tile for one map character (animated tiles are drawn on top)."""
    if ch == "T":
        return tree_tile(seed)
    if ch == ",":
        return flower_tile(seed)
    if ch == ":":
        return path_tile(seed)
    if ch == "#":
        return ruin_tile(seed)
    if ch == "m":
        return marsh_tile(seed)
    if ch == "r":
        return reeds_tile(seed)
    if ch == "f":
        return flagstone_tile(seed)
    if ch == "O":
        return pillar_tile(seed)
    if ch == "U":
        return statue_tile(seed)
    if ch == "u":
        return rubble_tile(seed)
    return grass_tile(seed)


JUNGLE_LEAVES = {"outline": (0, 70, 50), "dd": C["leaf_dd"], "d": C["leaf_d"], "mid": C["leaf"],
                 "l": C["leaf_l"], "vine": (90, 200, 60),
                 "flowers": [(255, 80, 200), (255, 150, 30), (255, 230, 0)]}


def canopy(cells, seed, palettes=(JUNGLE_LEAVES,), shadow=None):
    """Overhead canopy covering the given (row, col) tiles. Returns the surface
    (per-pixel alpha, includes its own drop shadow) and its top-left in map
    pixels. Leaves overhang the covered tiles a little on every side. Each leaf
    clump picks one of `palettes`, so several give a patchwork of colors."""
    shadow = shadow or SHADOW
    pad = 8
    rows = [r for r, _ in cells]
    cols = [c for _, c in cells]
    x0, y0 = min(cols) * TILE - pad, min(rows) * TILE - pad
    w = (max(cols) - min(cols) + 1) * TILE + 2 * pad + 4
    h = (max(rows) - min(rows) + 1) * TILE + 2 * pad + 6
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    rnd = random.Random(seed)
    blobs = []
    for r, c in cells:
        cx, cy = c * TILE - x0 + 8, r * TILE - y0 + 8
        for _ in range(3):
            blobs.append((cx + rnd.randint(-5, 5), cy + rnd.randint(-5, 5), rnd.randint(7, 10),
                          rnd.choice(palettes)))
    rnd.shuffle(blobs)
    for x, y, rad, _ in blobs:  # shadow cast down-right onto the ground
        pygame.draw.circle(s, (*shadow, 110), (x + 3, y + 5), rad + 1)
    for x, y, rad, pal in blobs:
        pygame.draw.circle(s, pal["outline"], (x, y), rad + 1)
    for x, y, rad, pal in blobs:
        pygame.draw.circle(s, pal["dd"], (x, y), rad)
    for x, y, rad, pal in blobs:  # each clump lit from the upper left
        pygame.draw.circle(s, pal["d"], (x - 1, y - 1), rad - 2)
    for x, y, rad, pal in blobs:
        pygame.draw.circle(s, pal["mid"], (x - 2, y - 2), max(2, rad - 5))
        pygame.draw.circle(s, pal["l"], (x - 3, y - 3), 1)
    mask = pygame.mask.from_surface(s, 254)
    for _ in range(len(cells) * 4):  # leaf flecks, vines and the odd flower
        x, y = rnd.randrange(w), rnd.randrange(h)
        if not mask.get_at((x, y)):
            continue
        pal = rnd.choice(palettes)
        kind = rnd.random()
        if kind < 0.6:
            s.set_at((x, y), pal["l"])
            if x + 1 < w and mask.get_at((x + 1, y)):
                s.set_at((x + 1, y), pal["mid"])
        elif kind < 0.85:
            for dy in range(rnd.randint(2, 5)):
                if y + dy < h and mask.get_at((x, y + dy)):
                    s.set_at((x, y + dy), pal["vine"])
        else:
            petal = rnd.choice(pal["flowers"])
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + dx < w and 0 <= y + dy < h and mask.get_at((x + dx, y + dy)):
                    s.set_at((x + dx, y + dy), petal)
            s.set_at((x, y), (255, 255, 200))
    return s, (x0, y0)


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


def jungle_backdrop(surf, t=0, seed=4):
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


# ---------------------------------------------------------------- lighting
SHADOW = (10, 25, 60)          # cool blue shade, laid over the map with alpha
SUN = (255, 248, 190)
_KEY = (255, 0, 255)


def _layer(w, h, alpha):
    s = pygame.Surface((w, h))
    s.fill(_KEY)
    s.set_colorkey(_KEY)
    s.set_alpha(alpha)
    return s


def map_shading(grid, shadow=SHADOW, sun=SUN, trees="T", walls="#G"):
    """Static light & shadow overlays for a tile map: a list of surfaces to blit
    in order. The sun is up-left, so trees and walls cast shadows down-right,
    water and the path sit lower than the grass, and walls are beveled.
    Each layer has one uniform alpha, so overlapping shadows never stack."""
    rows, cols = len(grid), len(grid[0])
    w, h = cols * TILE, rows * TILE

    def at(r, c):
        return grid[r][c] if 0 <= r < rows and 0 <= c < cols else "T"

    soft, core, light = _layer(w, h, 55), _layer(w, h, 80), _layer(w, h, 70)
    dapple = _layer(w, h, 30)
    rnd = random.Random(7)
    casters = trees + walls
    for r in range(rows):
        for c in range(cols):
            ch, x, y = at(r, c), c * TILE, r * TILE
            if ch in trees:  # leafy canopy silhouette
                pygame.draw.circle(soft, shadow, (x + 11, y + 12), 10)
                pygame.draw.circle(core, shadow, (x + 10, y + 11), 8)
                for _ in range(5):  # ragged leafy edge
                    pygame.draw.circle(soft, shadow, (x + rnd.randrange(10, 20), y + rnd.randrange(12, 22)), 3)
                    pygame.draw.circle(core, shadow, (x + rnd.randrange(8, 18), y + rnd.randrange(10, 20)), 2)
            elif ch in walls:  # tall walls
                pygame.draw.rect(soft, shadow, (x + 2, y + 2, TILE + 4, TILE + 5))
                pygame.draw.rect(core, shadow, (x + 1, y + 1, TILE + 3, TILE + 3))
    for r in range(rows):  # casters aren't shaded by their neighbors
        for c in range(cols):
            if at(r, c) in casters:
                rect = (c * TILE, r * TILE, TILE, TILE)
                soft.fill(_KEY, rect)
                core.fill(_KEY, rect)

    for r in range(rows):
        for c in range(cols):
            ch, x, y = at(r, c), c * TILE, r * TILE
            if ch == "~":  # banks shade the water, far shores catch the light
                if at(r - 1, c) not in "~=":
                    pygame.draw.rect(soft, shadow, (x, y, TILE, 6))
                    pygame.draw.rect(core, shadow, (x, y, TILE, 3))
                if at(r, c - 1) == "=":
                    pygame.draw.rect(core, shadow, (x, y, 3, TILE))
                elif at(r, c - 1) not in "~":
                    pygame.draw.rect(soft, shadow, (x, y, 5, TILE))
                    pygame.draw.rect(core, shadow, (x, y, 2, TILE))
                if at(r + 1, c) not in "~=":
                    pygame.draw.rect(light, C["white"], (x, y + 14, TILE, 2))
                if at(r, c + 1) not in "~=":
                    pygame.draw.rect(light, C["white"], (x + 14, y, 2, TILE))
            elif ch in walls:  # bevel: sunlit top, shaded wall face below
                if at(r - 1, c) not in walls:
                    pygame.draw.rect(light, sun, (x, y, TILE, 2))
                if at(r, c - 1) not in walls:
                    pygame.draw.rect(light, sun, (x, y, 1, TILE))
                if at(r + 1, c) not in walls:
                    pygame.draw.rect(core, shadow, (x, y + 12, TILE, 4))
                if at(r, c + 1) not in walls:
                    pygame.draw.rect(core, shadow, (x + 14, y, 2, TILE))
            elif ch == ":":  # worn trail sits a little below the grass
                if at(r - 1, c) not in ":=":
                    pygame.draw.rect(core, shadow, (x, y, TILE, 2))
                if at(r, c - 1) not in ":=":
                    pygame.draw.rect(core, shadow, (x, y, 2, TILE))
                if at(r + 1, c) not in ":=":
                    pygame.draw.rect(light, sun, (x, y + 15, TILE, 1))
                if at(r, c + 1) not in ":=":
                    pygame.draw.rect(light, sun, (x + 15, y, 1, TILE))
            elif ch in ".," and rnd.random() < 0.3:  # sun dapples through the canopy
                pygame.draw.ellipse(dapple, sun, (x + rnd.randrange(0, 8), y + rnd.randrange(0, 10), 8, 5))
    return [soft, core, dapple, light]


def vignette(w, h, strength=120, color=SHADOW):
    """Soft darkening toward the edges of the map."""
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    for y in range(h):
        ny = (y / (h - 1)) * 2 - 1
        for x in range(w):
            nx = (x / (w - 1)) * 2 - 1
            d = min(1.0, max(0.0, nx * nx * 0.7 + ny * ny * 0.7 - 0.3) / 1.1)
            if d:
                s.set_at((x, y), (*color, int(strength * d * d)))
    return s


def cloud_shadow(seed, w=110, h=56, color=SHADOW):
    """A blobby drifting cloud shadow."""
    rnd = random.Random(seed)
    s = _layer(w, h, 45)
    for _ in range(7):
        rw, rh = rnd.randrange(30, 56), rnd.randrange(18, 30)
        pygame.draw.ellipse(s, color, (rnd.randrange(0, w - rw), rnd.randrange(0, h - rh), rw, rh))
    return s


def glow(surf, center, radius, color, intensity=1.0):
    """Additive stepped halo, brightest in the middle."""
    g = pygame.Surface((radius * 2, radius * 2))
    rings = 4
    for i in range(rings):
        k = intensity * (i + 1) / rings * 0.22
        rr = radius - i * radius // rings
        pygame.draw.circle(g, [int(v * k) for v in color], (radius, radius), rr)
    surf.blit(g, (center[0] - radius, center[1] - radius), special_flags=pygame.BLEND_RGB_ADD)


def _crown(surf, x, y, r, colors, fruit, rnd):
    """A round tree crown of radius r, shaded like the ground trees' crowns."""
    dd, d, mid, l = colors
    k = r / 8
    pygame.draw.circle(surf, dd, (x, y), r)
    pygame.draw.circle(surf, d, (x, y - k), r - 1)
    pygame.draw.circle(surf, mid, (x - k, y - 2 * k), round(5 * k))
    pygame.draw.circle(surf, l, (x - 3 * k, y - 4 * k), max(1, round(2 * k)))
    for _ in range(round(6 * k * k)):
        a, dist = rnd.uniform(0, 2 * math.pi), rnd.uniform(0, r * 0.7)
        surf.set_at((round(x + math.cos(a) * dist), round(y + math.sin(a) * dist)), l)
    if fruit and rnd.random() < 0.4:
        col = rnd.choice(fruit)
        for _ in range(rnd.randint(2, 3)):
            a, dist = rnd.uniform(0, 2 * math.pi), rnd.uniform(0, r * 0.6)
            pygame.draw.rect(surf, col, (round(x + math.cos(a) * dist), round(y + math.sin(a) * dist), 2, 2))


def leaf_cover(w, h, crowns, fruit, n_clusters, seed, radius=(3, 5), twig_color=None):
    """A seamlessly tiling layer of leafy branches, each a short twig of round
    crowns styled like the world's trees, with plenty of gaps between them, for
    the semi-transparent foliage that drifts over the map."""
    rnd = random.Random(seed)
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    for _ in range(n_clusters):
        cx, cy = rnd.uniform(0, w), rnd.uniform(0, h)
        twig = rnd.uniform(0, 2 * math.pi)
        reach = rnd.uniform(10, 24)
        colors = rnd.choice(crowns)
        puffs = []                           # (x, y, radius, seed) along the twig
        steps = max(2, int(reach // radius[1]))
        for k in range(steps + 1):
            t = k / steps
            side = rnd.uniform(-1, 1) * radius[1] * 0.8
            puffs.append((cx + math.cos(twig) * reach * t - math.sin(twig) * side,
                          cy + math.sin(twig) * reach * t + math.cos(twig) * side,
                          rnd.randint(*radius), rnd.random()))
        for dx in (-w, 0, w):                # draw every branch 9 times so it wraps at the edges
            for dy in (-h, 0, h):
                ex, ey = cx + dx + math.cos(twig) * reach, cy + dy + math.sin(twig) * reach
                pygame.draw.line(s, twig_color or C["trunk"], (cx + dx, cy + dy), (ex, ey))
                for px, py, r, ps in puffs:
                    _crown(s, round(px + dx), round(py + dy), r, colors, fruit, random.Random(ps))
    return s


def leaf_frame(w, h, crowns, fruit, solid, fade, seed, fade_alpha=115, radius=(6, 11)):
    """A thick border of round tree crowns (styled like the world's trees) hugging
    all four edges of a w x h view. It is fully solid for the first `solid`
    pixels, then grows see-through until `fade` pixels in, where it (and any
    crowns bulging further in) sits at `fade_alpha`."""
    rnd = random.Random(seed)
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    shade = lambda col: tuple(int(v * 0.6) for v in col)
    band = max(2, solid // 2)                  # solid underlayer right at the edge
    s.fill(shade(crowns[0][0]) + (255,), (0, 0, w, band))
    s.fill(shade(crowns[0][0]) + (255,), (0, h - band, w, band))
    s.fill(shade(crowns[0][0]) + (255,), (0, 0, band, h))
    s.fill(shade(crowns[0][0]) + (255,), (w - band, 0, band, h))
    step = 5
    perimeter = [(x, 0, math.pi / 2) for x in range(0, w + step, step)] + \
                [(x, h, -math.pi / 2) for x in range(0, w + step, step)] + \
                [(0, y, 0.0) for y in range(0, h + step, step)] + \
                [(w, y, math.pi) for y in range(0, h + step, step)]
    # shaded crowns at the back, then sunlit ones: spread across the fading band, then packed at the edge
    for shaded, reach in ((True, fade * 0.75), (False, fade * 0.55), (False, solid * 0.4)):
        rnd.shuffle(perimeter)
        for ex, ey, inward in perimeter:
            d = rnd.uniform(-2, reach)
            along = rnd.uniform(-step, step)
            x = ex + math.cos(inward) * d - math.sin(inward) * along
            y = ey + math.sin(inward) * d + math.cos(inward) * along
            colors = rnd.choice(crowns)
            if shaded:
                colors = tuple(shade(c) for c in colors)
            _crown(s, round(x), round(y), rnd.randint(*radius), colors, None if shaded else fruit, rnd)
    # opacity by distance from the nearest edge: solid, then a smooth ramp down to fade_alpha
    mask = pygame.Surface((w, h), pygame.SRCALPHA)
    mask.fill((255, 255, 255, 255))
    for i in range(solid, fade):
        a = round(255 + (fade_alpha - 255) * (i - solid + 1) / (fade - solid))
        pygame.draw.rect(mask, (255, 255, 255, a), (i, i, w - 2 * i, h - 2 * i), 1)
    mask.fill((255, 255, 255, fade_alpha), (fade, fade, w - 2 * fade, h - 2 * fade))
    s.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return s


def blob_shadow(w, h, alpha=110, color=SHADOW):
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.ellipse(s, (*color, alpha), (0, 0, w, h))
    return s


backdrop = jungle_backdrop
