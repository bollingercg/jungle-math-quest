"""The overworlds you can explore: the steamy jungle, Autumn Hollow, the Lunar Base, the Training Camp
and Transit City.
Each new game gets a freshly generated map (mapgen.py) in the same legend as
the original hand-drawn maps below.

Map legend (shared by both worlds):
    T tree   . grass   , flowers / leaf pile   : trail   ~ water   = bridge
    # wall   G goal door   D dig site   ! Challenge Relic site   $ hidden treasure   S start
  The jungle adds:
    m marsh (shallow, walkable)   r reeds   f temple flagstones   O broken pillar   U stone idol   u rubble
  Autumn Hollow adds:
    Z cornstalks   P pumpkin   J jack-o'-lantern   H hay bale   F fence   C scarecrow
    ; graveyard ground   R tombstone   I iron fence   K dead tree   v pumpkin-patch soil   W giant pumpkin
  The Lunar Base reuses T (boulders), ~ (a rille, or moon canyon) and # (base hull), and adds:
    f landing-pad plating   A solar array   V rover   N antenna dish   L lander
  The Training Camp reuses T (trees), ~ (a pond) and # (stadium wall), and adds:
    f training mat   v sand   B bleachers   C cone   P flagpole   Q tire stack   W water cooler
  Transit City uses T for city blocks, : for roads, ~ for a canal (with = road bridges), # for the station, and adds:
    f tarmac / parking lot   v platform   A airplane   L control tower   N street lamp   V train car
    B bus   P bus stop   C bike rack   Q taxi   W subway entrance
Each canopy map uses one letter per secret grove; '.' means open sky.
"""
import art
import autumn
import camp
import city
import lunar
import mapgen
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


LAYOUT = ("map", "canopy", "site_relic", "challenge_sites", "map_chest", "ghosts")


class World:
    """One explorable overworld: its map, relics, art and flavor text.
    The map written out below is the original hand-drawn one; every new game
    gets its own procedurally generated map instead (see generate)."""
    cloud_shadows = True   # clouds drift their shadows over the map in cloudy weather
    fireflies = True       # fireflies come out at night
    trees = "T"            # tiles that cast round, leafy shadows

    def __init__(self, **kw):
        self.__dict__.update(kw)
        self.classic = {k: kw.get(k, []) for k in LAYOUT}
        self.generate(None)

    def generate(self, seed):
        """Lay out the map for a game: a fresh random map drawn from `seed`, or
        the hand-drawn map for None (games saved before maps were random)."""
        if seed is None:
            layout = self.classic
        else:
            layout = mapgen.generate(self.key, seed, self.solid, len(self.relics), len(self.challenge_relics),
                                     n_chests=sum(row.count("$") for row in self.classic["map"]),
                                     n_groves=len({ch for row in self.classic["canopy"] for ch in row} - {"."}))
        self.seed = seed
        self.__dict__.update(layout)
        self.rows, self.cols = len(self.map), len(self.map[0])
        assert all(len(row) == self.cols for row in self.map + self.canopy), self.key
        self.groves = sorted({ch for row in self.canopy for ch in row} - {"."})
        # walkable tile -> grove id, for every tile hidden under canopy
        self.grove_at = {(r, c): ch for r, row in enumerate(self.canopy) for c, ch in enumerate(row)
                         if ch != "." and self.map[r][c] not in self.solid}
        assert self.map[self.map_chest[0]][self.map_chest[1]] == "$", self.key
        self.chests = [(r, c) for r, row in enumerate(self.map) for c, ch in enumerate(row) if ch == "$"]
        self.start = next((row.index("S"), r) for r, row in enumerate(self.map) if "S" in row)
        self.width, self.height = self.cols * TILE, self.rows * TILE


JUNGLE = World(
    key="jungle",
    name="The Jungle",
    title="JUNGLE RELIC QUEST",
    title_colors=((255, 90, 40), (255, 222, 0)),
    tagline="A math adventure for brave archaeologists!",
    map=[
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
        "TTTTTTTTTTTTTTTTTTTD.TTTTTTTTTTTTTTT~~~~TTTTTTTTTTTTT############TTT",
        "TTTTTTTTTTTTTTTTTTTT.TTTTTTTTTTTTTTT~~~~TTTTTTTTTTTTT############TTT",
        "TTTTT.,.......,TTTTT:TTT,,.,,,,!TTTT~~~~TTT..TTTTTTTT############TTT",
        "TTTTT.,.......,TTTTT:TTT,,.,,,,TTTTT~~~~~TT..TTTTTTTT############TTT",
        "TTT........D.....TTT:TT.......DTT.TTT~~~~TTD:TTTTTTTT############TTT",
        "TTT...T:::::::::::::::::::::.....,TTT~~~~TTT:TTTTTTTT#####G######TTT",
        "TTT.TT.:,,...,..,TTTTTT.TT,:..,...TTT~~~~TTT:TTT..:::::::::......TTT",
        "TTT....:.........TTTTTTT...:..,.TTTTT~~~~TTT::::..:................T",
        "TTTTT..:.......TTTTTTTTTTTT:TTTTTTTTT~~~~TTTTTT...:................T",
        "TTTTT..:......:TTTTTTTTTTTT:TTTTTTTTT~~~~TTTTTT.,,:..........,,....T",
        "TTTTTTT:TTTTTT:TTTTTTTTTTTT:TTTTTTTTT~~~~TTTTTTT..:........,,....TTT",
        "TTTTTTT:TTTTTT:TTTTTTTTTTTT:TTTTTTTT~~~~~TTTTTTTTT:TTTTTTTTTTTTTTTTT",
        "TTTTTTT:TTTTTT:..TTTT......:...TTTTT~~~~TTTTTTTTTT:TTTTTTTTTTTTTTTTT",
        "TTTTTTT:TTTTTT..$TTT...D...:....TTTT~~~~TTTT......:...TTTTTTTTTTTTTT",
        "TTTTTTT:TTTTTTTTTTTT.......:....TTTT~~~~TTTT.TT...:...TTTTTTTTTTTTTT",
        "TTTTTTT:TTTTTTTTTTTT.......:....TTTT~~~~TTT.,TT...:..,,TTTTTTTTTTTTT",
        "TTTTT..:....TTTTTTTT.TTT...:::::::::====:::::::::::.TT.TTTTTT..DTTTT",
        "TTT..,.:......TTTTTT....,,......TTTT~~~~TTT.,,..,,....::::::::TTTTTT",
        "TTT..,.:..T...TTTTTT....,,......TT~~~~~~TTT.,,..,,.....TTTTTT.TTTTTT",
        "TTT....:..T...TTTTTT............TT~~~~~TTTT...D,.......TTTTTT...TTTT",
        "TTT....:::.,,,TTTTTTT...,,:...,TTT~~~~~TTTT............TTTTTTTTTTTTT",
        "TTTTT....:.,TTTTTTTTTTTTTT:TTTTTTT~~~~~TTTTT..........TTTTTTTTTTTTTT",
        "TTTTT,...:,..mmrTTTTTTTTTT:TTTTTTT~~~~~TTTTT,,..:.....TTTTT########T",
        "TTTTTTTTT:TTTmmmm~~rTTTTTT:TTTTTTT~~~~~TTTTTTTTT:TTTTTTTTTT#OffffO#T",
        "TTTTTTTTT:TTTrmm~~~mTTTTTT:TTTTTTT~~~~~TTTTTTTTT:TTTTTTTTTT#ffUUff#T",
        "TTTTTTTTT:TTTmm~~=~mrTTTTT::::.TTT~~~~~TTTTTTTTT:TTTTTTT.$TuOffffOuT",
        "TTT..D::::TTTmm~~=~mTTTTTTT..DTTTT~~~~~TTTTTTTTT:::::::::.fffffffffT",
        "TTTTT.TTT:TTTmmm~=mDTTTTTTTTTTTTTTTT~~~~TTTTTTTT:TTTTTTTTTTOffDffOfT",
        "TTTTTTTTT:TTTrmm~=mrTTTTTTTTTTTTTTTT~~~~TTTTTTTT:TTTTTTTTTTffuffffuT",
        "TTTTTTTTT:TTmmm~~mmmmmmm~~~mmrr~~~~~~~~~TTTT....:.......,.ffffTTTTTT",
        "TTTTT.,..:..,mmrmmmmrmmm~~~mmm~~~~~T~~~~TTTD....:...........TTT!TTTT",
        "TTTTT.,..:...mmmmr~mTTTTTTTTTTTTTTTT~~~~TTT.....:...........TTT.TTTT",
        "TTT..,...:....mm~~rTTTTTTTTTTTTTTTTT~~~~TTT,....:,,.........TTT.TTTT",
        "TTT..,...:::::::::::::::::::::::::::====:::::::::....,..........TTTT",
        "TTT..,...:.......TTTTTTTTTTTT:TTTTTTT~~~~TT.....TT...,..........TTTT",
        "TTT...::::.......TTTTTTTTTTTT:TTTTTTT~~~~TT.....TT........,.....TTTT",
        "TTT...S,,.T,,.,,.TTTTTTTTTTTT:TTTTTTT~~~~TT...........,,........TTTT",
        "TTTTT..........TTTTTTTTTTTTTT:.TTTTTT~~~~TTT...,.D...,........TTTTTT",
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTT..TTTTTT~~~~TTTTTTTTTTTTTTTTTTTTTTTTTTT",
        "TTTTTTTTTTTTTTTTTTTTTTTTTTT...DTTTTTT~~~~TTTTTTTTTTTTTTTTTTTTTTTTTTT",
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
    ],
    canopy=[
        "....................................................................",
        ".................cccccc..................eeeeee.....................",
        "...............ccccccccc................eeeeeeee....................",
        "...............ccccccccc................eeeeeeee....................",
        "...............ccccccccc................eeeeeeee....................",
        "...............ccccccccc................eeeeeeee....................",
        "...............ccccccccc................eeeeeeee....................",
        "...............ccccccccc................eeeeeeee....................",
        ".................cccccc.................eeeeeeee....................",
        ".................cccccc.................eeeeeeee....................",
        ".........................................eeeeee.....................",
        "...........bbbbbbbbb................................................",
        "...........bbbbbbbbb................................................",
        "...........bbbbbbbbb................................................",
        "...........bbbbbbbbb................................................",
        "...........bbbbbbbbb.....................................fffffffff..",
        "...........bbbbbbbbb.....................................fffffffff..",
        ".......................................................ffffffffffff.",
        ".......................................................ffffffffffff.",
        ".......................................................ffffffffffff.",
        ".......................................................ffffffffffff.",
        ".........................................................fffffffff..",
        "......................ddddddddddd........................fffffffff..",
        "......................ddddddddddd...................................",
        "..aaaaaaaaa..........dddddddddddddd............ggggggggggg..........",
        ".aaaaaaaaaaaa........dddddddddddddd..........gggggggggggggg.........",
        ".aaaaaaaaaaaa........dddddddddddddd..........gggggggggggggg.........",
        ".aaaaaaaaaaaa........dddddddddddddd..........gggggggggggggg.........",
        ".aaaaaaaaaaaa.........ddddddddddd..............ggggggggggg..........",
        ".aaaaaaaaaaaa.........ddddddddddd..............ggggggggggg..........",
        "..aaaaaaaaa.........................................................",
        "....................................................................",
        "........................hhhhhhhhhhh.................................",
        "........................hhhhhhhhhhh.................................",
        "......................hhhhhhhhhhhhhh................................",
        "......................hhhhhhhhhhhhhh................................",
        "......................hhhhhhhhhhhhhh................................",
        "......................hhhhhhhhhhhhhh................................",
        "......................hhhhhhhhhhhhhh................................",
        "......................hhhhhhhhhhhhhh................................",
        "........................hhhhhhhhhhh.................................",
        "....................................................................",
    ],
    site_relic={  # dig site (row, col) -> relic index in relics
        (1, 19): 2, (5, 11): 11, (5, 30): 1, (5, 43): 6,
        (14, 23): 3, (17, 63): 8, (20, 46): 5, (27, 5): 0,
        (27, 29): 4, (28, 19): 9, (28, 62): 7, (40, 30): 10,
        (31, 43): 12, (38, 49): 13,  # factors & multiples
    },
    solid=set("T~#GrOUu"),
    challenge_sites={(3, 31): 0, (31, 63): 1},  # bonus remainder sites -> challenge_relics
    map_chest=(14, 16),  # the treasure chest holding the treasure map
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
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
        "TTTTTTTTTTTTTTTTTTTTZZZZZZZZZZZZZZZZZZZZTTTTTTTTT##############TTTTT",
        "TTTT..,...D.TTTTTTTTZ:::::::Z:::::::::!ZTTTTTTTTT##############TTTTT",
        "TT.......:...TTTTTTTZ:ZZZZZ:Z:ZZZZZZZZ:ZTTT,....J###############J..T",
        "TT.TTT...:...TTTTTTTZ:ZZZZZ:Z:ZZ.....Z:ZTTT,.....###############J..T",
        "TT.TTT...:...TTTTTTTZ:ZZ::::::ZZ.....Z:Z...:.....#######G#######J..T",
        "TT.......:..,,.TTTTTZ:ZZ:ZZZZZZZ..D..Z:Z...:..P...P....J:J.P.......T",
        "TTTT.....:..,,.TTTTTZ:ZZ:Z...........Z:Z...:...........J:J.......TTT",
        "TTTT..,..:......TTTTZ::::Z...........Z:Z...:....P......J:J....P..TTT",
        "TTTTTTTTT:TT.TTTTTTTZZZZ:Z...........Z:Z...:............:.....P..TTT",
        "TTTTTTTTT:TT.TTTTTTTZZZZ:Z..C..ZZZ:ZZZ:Z...:..P...P.....:..P..D..TTT",
        "TTTTTTTTT:TTTTTTTTTTZZZZ:Z.....ZZZ:ZZZ:Z...:.D..........:........TTT",
        "TTD..TTTT:TTTTTTTTTTZ::::Z.....ZZ::ZZ::Z...::::::::::::::....P..PTTT",
        "TT..::::::::::::.TTTZ:ZZZZZZ:ZZZZ:ZZZ:ZZ...:..,,..F..P....P..P.TTTTT",
        "TT..,,...:.....TTTTTZ:::::::::::::::::::::::.TTT..FFFFFFFFFFFFTTTTTT",
        "TTTTTT...:.TTTTTTTTTZZZZZZZZ:ZZZZZZZZZZZTTT:.TTTTTTTTTTT.$TTTTTTTTTT",
        "TTTTTT...:.TTTTTTTTTT.......:......TTT..TTT:.TTTTTTTTTTT..TTTTTTTTTT",
        "TT..,,...:.TTTT.D..TT.......:......TTT.....:...TTTTTT.........TTTTTT",
        "TT..,,...:.TTTT.:..TT.......:......TTT.....:...TTTTTT.........TTTTTT",
        "TT.....:::::::::::::::::::::::::::::::::::::::::::::::::::::::...TTT",
        "~~~~~~~~~~~=~~~~~~~~~~~~~~~~.,,...TTTD:........TTT.~~~~~~~=~~~~~~~~~",
        "~~~~~~~~~~~=~~~~~~~~~~~~~~~~~~~~~~~~~~=~~~~~~~~~~~~~~~~~~~=~~~~~~~~~",
        "TT....,....:.....TTTTTTTTTTT~~~~~~~~~~=~~~~~~~~~~~~.......:..,...TTT",
        "TT..D......:....TTTTTTTTTTTTTTTTTTTTTT:TTIIIIIIIIIIIIIIII.:......TTT",
        "TTTT.......:...TTTTTTTTTTTTTTTTTTTTTTT:TTIR;R;R;K;R;R;R;I.:......TTT",
        "TTTT.......:...TTTTTTT,,.TTTTTTTTTTTT.:.TI;;;;;;;;;;;;;;;.:..D...TTT",
        "TTTTTTTTTTT:TTTTTTTTTT,TTTTTTTTTTTTTT.:.TIR;R;;;D;;;R;R;I.:....TTTTT",
        "TTTTTTTTTTT:TTTTTT..D..TTTTTTTTTTTTT..:..;;;;;;;;;;;;;;;I.:....TTTTT",
        "TTFFFFFFFFF:FFFTTT.TTTTTTTTTTTTTTTTTTT:TTIR;R;K;;;R;R;R;IT:TTTTTTTTT",
        "TF..H..H...:...FTT.TTTTTTTTTTTT...,,..:..I;;J;;;;;;;J;;;I.:...P...JT",
        "TF.........:...FTT.TTTTTTTTTTTT...,,..:..IIIIIIIIIIIIIIII.:......TTT",
        "TF........C:...FTT.TTT..,.TTTTT.......:......TTTTTTTTP...P:..P...TTT",
        "TF....P...::::::::::::::::::::::::::::::::::::::::::::::::::....JTTT",
        "TF..H......:...FJvvvvvvvJTTTT.TTTTTTTTTTTTTTTTTTTTTTT....P:......TTT",
        "TF.........:...FPvPvPvPvPTTTT.TTTTTTTTTTTTTTTTTTTTTTTTT..P:......TTT",
        "TF....,....:...FvvvvDvvvv..,...,TTTTTTT....$.TTTTTTTTTT..P:P..D.J..T",
        "TF....,....:...FPvPvWvPvP..,...,TTTTTTT......TTTTTTTTTT...:........T",
        "TF....S....:...FvvvvCvvvv...D...TTTTTTT.................P.:..P.....T",
        "TF....H....:...FPvPvPvPvPTT.,.TTTTTTTTTTT....TTTTTTTTTT...:..P.TTTTT",
        "TF....HH...:...FTvvvvvvvTTT.,.TTTTTTTTTTT..,.TTTTTTTTTT..J:J.!.TTTTT",
        "TFFFFFFFFFFFFFFFTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
    ],
    canopy=[
        "....................................................................",
        "...aaaaaaaaaaa......................................................",
        "..aaaaaaaaaaaaa.....................................................",
        "...aaaaaaaaaaa......................................................",
        "...aaaaaaaaaaa......................................................",
        "....................................................................",
        "....................................................................",
        "..bbbbb.............................................................",
        "..bbbbb.............................................................",
        ".bbbbbbbb...........................................................",
        ".bbbbbbbb...........................................................",
        ".bbbbbbbb...........................................................",
        ".bbbbbbbb...........................................................",
        "....................................................................",
        ".............hhhhh....................................ccccccc.......",
        "............hhhhhhhh................................cccccccccc......",
        "............hhhhhhhh................................cccccccccc......",
        ".............hhhhhhh................................................",
        ".............hhhhhhh................................................",
        "....................................................................",
        "....................................................................",
        "....................................................................",
        "....................................................................",
        ".................dddddddddd................................gggggggg.",
        "................dddddddddddd...............................gggggggg.",
        "................dddddddddddd...............................gggggggg.",
        "................dddddddddddd...............................gggggggg.",
        "................ddddddddddd.................................gggggg..",
        "................dddddd..............................................",
        "................ddddd...............................................",
        "................ddddd...............................................",
        "....................................................................",
        "....................................................................",
        ".........................eeeeeeeee.....fffffff......................",
        ".........................eeeeeeeee....ffffffffff....................",
        ".........................eeeeeeeee....ffffffffff....................",
        ".........................eeeeeeeee....ffffffffff....................",
        ".........................eeeeeeeee....ffffffff......................",
        ".........................eeeeeeeee....ffffffff......................",
        ".........................eeeeeeee......fffffff......................",
        "....................................................................",
        "....................................................................",
    ],
    site_relic={
        (2, 10): 5, (6, 34): 4, (10, 62): 7, (12, 2): 0,
        (17, 16): 9, (23, 4): 8, (25, 61): 10, (26, 48): 3,
        (27, 20): 2, (35, 20): 6, (35, 62): 1, (37, 28): 11,
        (11, 45): 12, (20, 37): 13,  # factors & multiples
    },
    solid=set("T~#GZPJHFCRIKW"),
    challenge_sites={(2, 38): 0, (39, 61): 1},
    ghosts=[(8, 57), (27, 48)],  # where friendly ghosts float about
    map_chest=(35, 43),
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

# The Lunar Base has no hand-drawn map: its "classic" layout is just one drawn from a fixed seed.
LUNAR_SOLID = set("T~#GAVNL")
LUNAR_MAP = mapgen.generate("lunar", 0, LUNAR_SOLID, len(lunar.RELICS), len(lunar.CHALLENGE_RELICS))

LUNAR = World(
    key="lunar",
    name="Lunar Base",
    title="LUNAR BASE QUEST",
    title_colors=((30, 60, 160), (250, 250, 255)),
    tagline="Moon rocks, rovers and a secret space base!",
    **LUNAR_MAP,
    solid=LUNAR_SOLID,
    relics=lunar.RELICS,
    challenge_relics=lunar.CHALLENGE_RELICS,
    relic_rows=lunar.RELIC_ROWS,
    art=lunar,
    walls="#G",
    shadow=lunar.SHADOW,
    sun=lunar.SUN,
    vignette=170,
    glows={"N": (255, 90, 90)},
    guide="Professor Beep",
    guide_rows=lunar.BEEP,
    goal="Moon Base Alpha",
    goal_hint="Walk up the landing-pad path to the airlock door!",
    secret="hidden crater",
    secret_cover="the dark crater shadows",
    secret_found="Ooh, a hidden crater in the shadows!",
    chest_found="A hidden supply crate!",
    grove_icon=lunar.CRATER,
    grove_color=(140, 170, 255),
    critters="dust",
    cloud_shadows=False,
    fireflies=False,
    weather=("clear", "clear", "clear", "dust", "meteors"),
    animals=("beep", "static", "ping", "radio", "rover", "comms"),
    animal_label="Radio chatter and rover sounds",
)

# The Training Camp's "classic" layout is drawn from a fixed seed too.
CAMP_SOLID = set("T~#GBCPQW")
CAMP_MAP = mapgen.generate("camp", 0, CAMP_SOLID, len(camp.RELICS), len(camp.CHALLENGE_RELICS))

CAMP = World(
    key="camp",
    name="Training Camp",
    title="TRAINING CAMP QUEST",
    title_colors=((220, 70, 30), (255, 226, 60)),
    tagline="Cones, whistles and a grand stadium to reach!",
    **CAMP_MAP,
    solid=CAMP_SOLID,
    relics=camp.RELICS,
    challenge_relics=camp.CHALLENGE_RELICS,
    relic_rows=camp.RELIC_ROWS,
    art=camp,
    walls="#G",
    shadow=camp.SHADOW,
    sun=camp.SUN,
    vignette=110,
    glows={},
    guide="Coach Tuck",
    guide_rows=camp.TORTOISE,
    goal="Grand Stadium",
    goal_hint="Walk up the cone-lined path to the stadium gate!",
    secret="secret spot",
    secret_cover="the big striped tents",
    secret_found="Ooh, a secret spot under the stripes!",
    chest_found="A hidden gear bag!",
    grove_icon=camp.TENT,
    grove_color=(255, 120, 90),
    critters="butterflies",
    weather=("clear", "clear", "clear", "cloudy", "cloudy", "overcast", "rain", "storm"),
    animals=("whistle", "cheer", "bounce", "songbird", "clap", "frog"),
    animal_label="Camp sounds",
)

# Transit City's "classic" layout is drawn from a fixed seed too.
CITY_SOLID = set("T~#GALNVBPCQW")
CITY_MAP = mapgen.generate("city", 0, CITY_SOLID, len(city.RELICS), len(city.CHALLENGE_RELICS))

CITY = World(
    key="city",
    name="Transit City",
    title="TRANSIT CITY QUEST",
    title_colors=((40, 90, 170), (255, 200, 40)),
    tagline="Trains, planes, buses and a grand old station!",
    **CITY_MAP,
    solid=CITY_SOLID,
    relics=city.RELICS,
    challenge_relics=city.CHALLENGE_RELICS,
    relic_rows=city.RELIC_ROWS,
    art=city,
    walls="#GT",
    trees="",          # city blocks cast square shadows, like walls, not round tree shadows
    shadow=city.SHADOW,
    sun=city.SUN,
    vignette=120,
    glows={"N": (255, 214, 120)},
    guide="Conductor Coo",
    guide_rows=city.PIGEON,
    goal="Grand Station",
    goal_hint="Walk up the lamp-lined road to the station doors!",
    secret="secret spot",
    secret_cover="overpasses, station roofs and park trees",
    secret_found="Ooh, a secret spot tucked out of sight!",
    chest_found="A lost suitcase full of goodies!",
    grove_icon=city.ROOF,
    grove_color=(120, 200, 255),
    critters="butterflies",
    fireflies=False,
    weather=("clear", "clear", "cloudy", "cloudy", "overcast", "rain", "storm", "fog", "snow"),
    animals=("honk", "bell", "train", "jet", "pigeon", "crosswalk"),
    animal_label="City traffic sounds",
)

WORLDS = [JUNGLE, AUTUMN, LUNAR, CAMP, CITY]
