"""The overworld maps you can explore: the steamy jungle and Autumn Hollow.

Map legend (shared by both worlds):
    T tree   . grass   , flowers / leaf pile   : trail   ~ water   = bridge
    # wall   G goal door   D dig site   ! Challenge Relic site   $ hidden treasure   S start
  Autumn Hollow adds:
    Z cornstalks   P pumpkin   J jack-o'-lantern   H hay bale   F fence   C scarecrow
Each canopy map uses one letter per secret grove; '.' means open sky.
"""
import art
import autumn
from art import TILE

JUNGLE_LEAF = [
    "......GG",
    "....GGGg",
    "..GGGGgg",
    ".GGGgGgg",
    ".GGgGGg.",
    "GGgGGg..",
    "GgGgg...",
    "gg......",
]


class World:
    """One explorable overworld: its map, relics, art and flavor text."""

    def __init__(self, **kw):
        self.__dict__.update(kw)
        self.rows, self.cols = len(self.map), len(self.map[0])
        assert all(len(row) == self.cols for row in self.map + self.canopy), self.key
        self.groves = sorted({ch for row in self.canopy for ch in row} - {"."})
        # walkable tile -> grove id, for every tile hidden under canopy
        self.grove_at = {(r, c): ch for r, row in enumerate(self.canopy) for c, ch in enumerate(row)
                         if ch != "." and self.map[r][c] not in self.solid}
        assert self.map[self.map_chest[0]][self.map_chest[1]] == "$", self.key
        self.start = next((row.index("S"), r) for r, row in enumerate(self.map) if "S" in row)
        self.width, self.height = self.cols * TILE, self.rows * TILE


JUNGLE = World(
    key="jungle",
    name="The Jungle",
    title="JUNGLE RELIC QUEST",
    title_colors=((255, 90, 40), (255, 222, 0)),
    tagline="A math adventure for brave archaeologists!",
    map=[
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
        "TTTTTTTTTTTTTD.TTTTTTTTTT~~~TTTTTTTTT#########TT",
        "TTT.,.....,TTT:TT,.,,,!TT~~~TT..TTTTT#########TT",
        "TT......D...TT:T.....DT.TT~~~TD:TTTTT#########TT",
        "TT..T:::::::::::::::...,TT~~~TT:TTTTT####G####TT",
        "TT.T.:,..,.,TTTT.T,:.,..TT~~~TT:TT.:::::::....TT",
        "TT...:......TTTTT..:.,.TTT~~~TT:::.:...........T",
        "TTT..:....:TTTTTTTT:TTTTTT~~~TTTT.,:.......,...T",
        "TTTTT:TTTT:TTTTTTTT:TTTTTT~~~TTTTT.:......,...TT",
        "TTTTT:TTTT:.TTT....:..TTT~~~TTTTTTT:TTTTTTTTTTTT",
        "TTTTT:TTTT.$TT..D..:...TT~~~TTT....:..TTTTTTTTTT",
        "TTTTT:TTTTTTTT.....:...TT~~~TT.,T..:.,,TTTTTTTTT",
        "TTT..:...TTTTT.TT..::::::===::::::::.T.TTTT.DTTT",
        "TT.,.:....TTTT...,.....TT~~~TT.,..,...::::::TTTT",
        "TT.D.:.T..TTTT.........T~~~TTT..D,.....TTTT..TTT",
        "TT...::.,,TTTTT..,:..,TT~~~TTT.........TTTTTTTTT",
        "TTT,..:,.TTTTTTTTT:TTTTT~~~TTTT,..:...TTTTTTTTTT",
        "TTTTTT:TTTTTTTTTTT:TTTTT~~~TTTTTTT:TTTTTTTTTTTTT",
        "TTTTTT:TTTTTTTTTTT:::.TT~~~TTTTTTT:TTTT.$TTTTTTT",
        "TT.D:::TTTTTTTTTTTT.DTTT~~~TTTTTTT::::::.TTTTTTT",
        "TTT.TT:TTTTTTTTTTTTTTTTTT~~~TTTTTT:TTTTTTTTTTTTT",
        "TTTTTT:TTTTTTTTTTTTTTTTTT~~~TTT...:....,....TTTT",
        "TTT.,.:...,TTTTTTTTTTTTTT~~~TT....:........T!TTT",
        "TT.,..:.....TTTTTTTTTTTTT~~~TT,...:,.....D.T.TTT",
        "TT.,..:::::::::::::::::::===:::::::..,.......TTT",
        "TT..:::.....TTTTTTTT:TTTTT~~~T....T......,...TTT",
        "TT..S,.T,.,.TTTTTTTT:TTTTT~~~T........,......TTT",
        "TTT........TTTTTTTTT:.TTTT~~~TT..,...,......TTTT",
        "TTTTTTTTTTTTTTTTTTT..DTTTT~~~TTTTTTTTTTTTTTTTTTT",
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
    ],
    canopy=[
        "................................................",
        "............cccc.............eeee...............",
        "...........cccccc...........eeeeee..............",
        "...........cccccc...........eeeeee..............",
        "...........cccccc...........eeeeee..............",
        "...........cccccc...........eeeeee..............",
        "............cccc............eeeeee..............",
        ".............................eeee...............",
        "........bbbbbb..................................",
        "........bbbbbb..................................",
        "........bbbbbb..................................",
        "........bbbbbb..........................ffffff..",
        ".......................................ffffffff.",
        ".......................................ffffffff.",
        ".......................................ffffffff.",
        "........................................ffffff..",
        "................ddddddd.........................",
        "..aaaaaa.......ddddddddd.........gggggggg.......",
        ".aaaaaaaa......ddddddddd........gggggggggg......",
        ".aaaaaaaa......ddddddddd........gggggggggg......",
        ".aaaaaaaa.......ddddddd..........gggggggg.......",
        "..aaaaaa........................................",
        "................................................",
        ".................hhhhhhh........................",
        "................hhhhhhhhh.......................",
        "................hhhhhhhhh.......................",
        "................hhhhhhhhh.......................",
        "................hhhhhhhhh.......................",
        ".................hhhhhhh........................",
        "................................................",
    ],
    site_relic={  # dig site (row, col) -> relic index in relics
        (1, 13): 2, (3, 8): 11, (3, 21): 1, (3, 30): 6,
        (10, 16): 3, (12, 44): 8, (14, 3): 9, (14, 32): 5,
        (19, 3): 0, (19, 20): 4, (23, 41): 7, (28, 21): 10,
    },
    solid=set("T~#G"),
    challenge_sites={(2, 22): 0, (22, 44): 1},  # bonus remainder sites -> challenge_relics
    map_chest=(10, 11),  # the treasure chest holding the treasure map
    relics=art.RELICS,
    challenge_relics=art.CHALLENGE_RELICS,
    relic_rows=art.RELIC_ROWS,
    art=art,
    walls="#G",
    shadow=art.SHADOW,
    sun=art.SUN,
    vignette=120,
    glows={},
    guide="Professor Tuki",
    guide_rows=art.TOUCAN,
    goal="Lost Temple",
    goal_hint="Walk to the golden door in the ruins!",
    secret="secret grove",
    secret_cover="the big leafy canopy",
    secret_found="Ooh, a secret grove under the leaves!",
    chest_found="A hidden treasure chest!",
    grove_icon=JUNGLE_LEAF,
    grove_color=(140, 252, 105),
    critters="butterflies",
    weather=("clear", "clear", "cloudy", "overcast", "rain", "rain", "storm", "fog"),  # repeats = more often
    animals=("frog", "monkey", "parrot", "songbird", "toucan", "elephant"),
    animal_label="Jungle animal sounds",
)

AUTUMN = World(
    key="autumn",
    name="Autumn Hollow",
    title="AUTUMN HOLLOW QUEST",
    title_colors=((120, 40, 160), (255, 150, 30)),
    tagline="Pumpkins, corn mazes and a spooky old manor!",
    map=[
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
        "TTTTTTTTTTTTTTZZZZZZZZZZZZZZZTTTTT###########TTT",
        "TTT.,..D.TTTTTZ:::::Z::::::!ZTTTTT###########TTT",
        "TT....:...TTTTZ:ZZZ:Z:ZZZZZ:ZT,..J###########J.T",
        "TT.T..:...TTTTZ:Z:::::Z...Z:Z.:...#####G#####J.T",
        "TT....:..,.TTTZ:Z:ZZZZZ.D.Z:Z.:.P..P..J:J.P....T",
        "TTT.,.:.....TTZ:::Z.......Z:Z.:..P....J:J...P.TT",
        "TTTTTT:TT.TTTTZZZ:Z.C.ZZ:ZZ:Z.:.P..P...:..P.D.TT",
        "TTD.TT:TTTTTTTZ:::Z...Z::Z::Z.::::::::::...P.PTT",
        "TT.:::::::::.TZ:ZZZZ:ZZ:ZZ:ZZ.:.,..F.P...P.P.TTT",
        "TT.,..:....TTTZ::::::::::::::::.T..FFFFFFFFFTTTT",
        "TTTT..:.TTTTTTZZZZZZ:ZZZZZZZZT:.TTTTTTT.$TTTTTTT",
        "TT.,..:.TTT.D.T.....:....TT...:..TTTT.......TTTT",
        "TT...:::::::::::::::::::::::::::::::::::::::..TT",
        "~~~~~~~~=~~~~~~~~~~~.,..TT.:...D.TT.~~~~~=~~~~~~",
        "~~~~~~~~=~~~~~~~~~~~~~~~~~~=~~~~~~~~~~~~~=~~~~~~",
        "TT..,...:....TTTTTTT~~~~~~~=~~~~~~~~.....:.,..TT",
        "TT.D....:...TTTTTTTTTTTTTTT:TTTTTTTT.,...:....TT",
        "TTT.....:..TTTTT,.TTTTTTTT.:.TTTTTTTTT...:.D..TT",
        "TTTTTTTT:TTTT.D..TTTTTTTT..:..,TTTTTTTT..:...TTT",
        "TTFFFFFF:FFTT.TTTTTTTTTTTTT:TTTTTTTTTTTTT:TTTTTT",
        "TF.H.H..:..FT.TTTTTTTT.D,..:..TTTTTTT.,..:..P.JT",
        "TF.....C:..FT.TT.,.TTT.....:....TTTTTP..P:.P..TT",
        "TF..P..::::::::::::::::::::::::::::::::::::..JTT",
        "TF.H....:..FTTTTTTTTT.TTTTTTTTTTTTTTT...P:....TT",
        "TF..,...:..FTTTTTT.,..,TTTTT..$.TTTTTT..P:P.DJ.T",
        "TF..S...:..FTTTTTT..D..TTTTT...........P.:.P...T",
        "TF..HH..:..FTTTTTTT.,.TTTTTTT.,.TTTTTT..J:J!.TTT",
        "TFFFFFFFFFFFTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
    ],
    canopy=[
        "................................................",
        "...aaaaaaa......................................",
        "..aaaaaaaaa.....................................",
        "...aaaaaaa......................................",
        "................................................",
        "................................................",
        "..bbb...........................................",
        ".bbbbb..........................................",
        ".bbbbb..........................................",
        "................................................",
        "..........hhh.........................ccccc.....",
        ".........hhhhh.......................ccccccc....",
        "..........hhhh..................................",
        "................................................",
        "................................................",
        "................................................",
        "................................................",
        ".............dddddd.......................ggggg.",
        "............dddddddd......................ggggg.",
        "............ddddddd........................ggg..",
        "............dddd................................",
        "............ddd.................................",
        "................................................",
        "................................................",
        ".................eeeeeee....ffff................",
        ".................eeeeeee...ffffff...............",
        ".................eeeeeee...fffff................",
        "..................eeeee.....ffff................",
        "................................................",
        "................................................",
    ],
    site_relic={
        (2, 7): 5, (5, 24): 4, (7, 44): 7, (8, 2): 0,
        (12, 12): 9, (14, 31): 3, (17, 3): 8, (18, 43): 10,
        (19, 14): 2, (21, 23): 6, (25, 44): 1, (26, 20): 11,
    },
    solid=set("T~#GZPJHFC"),
    challenge_sites={(2, 27): 0, (27, 43): 1},
    map_chest=(25, 30),
    relics=autumn.RELICS,
    challenge_relics=autumn.CHALLENGE_RELICS,
    relic_rows=autumn.RELIC_ROWS,
    art=autumn,
    walls="#GZ",
    shadow=autumn.SHADOW,
    sun=autumn.SUN,
    vignette=150,
    glows={"J": (255, 150, 30)},
    guide="Professor Hoot",
    guide_rows=autumn.OWL,
    goal="Old Hollow Manor",
    goal_hint="Walk up the jack-o'-lantern path to the manor door!",
    secret="hidden hollow",
    secret_cover="the colorful treetops",
    secret_found="Ooh, a hidden hollow under the fall leaves!",
    chest_found="A hidden trick-or-treat pail full of candy!",
    grove_icon=autumn.MAPLE,
    grove_color=(255, 170, 60),
    critters="leaves",
    weather=("clear", "cloudy", "cloudy", "overcast", "rain", "storm", "fog", "fog", "snow"),
    animals=("owl", "crow", "cricket", "wolf", "ghost", "cat"),
    animal_label="Spooky forest sounds",
)

WORLDS = [JUNGLE, AUTUMN]
