"""Procedural overworld maps: every new game gets a freshly drawn world.

generate() lays out a map in the same tile legend as the hand-drawn maps in
worlds.py: a river cut by bridges, a few themed landmarks (the goal building
first), grassy clearings joined up by winding trails, then the dig sites,
treasure chests and secret groves spread out over the reachable ground.
The same seed always draws the same map, so a saved game can rebuild it.
"""
import heapq
import math
import random
from collections import deque

ROWS, COLS = 42, 68
GROUND = set(".,mf;v")   # open ground a dig site or chest may sit on
STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _pad(core, doors, floor):
    """Wrap a landmark's core in a ring of untouched tiles and open its doors:
    each (side, i) door gets an 'e' (trail end) in the ring, with floor cut
    inward from it until it meets the landmark's walkable ground."""
    h, w = len(core), len(core[0])
    p = [[" "] * (w + 2) for _ in range(h + 2)]
    for r in range(h):
        for c in range(w):
            p[r + 1][c + 1] = core[r][c]
    for side, i in doors:
        (r, c), (dr, dc) = {"N": ((0, i + 1), (1, 0)), "S": ((h + 1, i + 1), (-1, 0)),
                            "W": ((i + 1, 0), (0, 1)), "E": ((i + 1, w + 1), (0, -1))}[side]
        p[r][c] = "e"
        r, c = r + dr, c + dc
        while 0 < r <= h and 0 < c <= w and p[r][c] in " #ZFI~ruOAVNLBCPQW":
            p[r][c] = floor
            r, c = r + dr, c + dc
    return p


def _ellipse(h, w, rnd, wobble=0.15):
    cy, cx, ry, rx = (h - 1) / 2, (w - 1) / 2, h / 2, w / 2
    return [[((r - cy) / ry) ** 2 + ((c - cx) / rx) ** 2 <= 1 - rnd.uniform(0, wobble) for c in range(w)]
            for r in range(h)]


# ------------------------------------------------------------ jungle landmarks
def temple(rnd):
    """The Lost Temple: a block of ruined walls with the golden door underneath."""
    w, h = rnd.randint(10, 14), rnd.randint(4, 6)
    gc = w // 2 + rnd.randint(-2, 2)
    core = [["#"] * w for _ in range(h)]
    core[-1][gc] = "G"
    for r in rnd.sample(range(1, h - 1), 2):  # crumbled stones at the walls' edges
        core[r][rnd.choice((0, w - 1))] = "u"
    p = _pad(core, [], ".")
    p[-1][gc + 1] = "e"
    return dict(patch=p, goal=(h + 1, gc + 1))


def shrine(rnd):
    """Flagstone ruins with pillars, rubble and a pair of stone idols."""
    w, h = rnd.randint(8, 10), rnd.randint(6, 7)
    core = [["f"] * w for _ in range(h)]
    core[0] = ["#"] * w
    for r in (1, 2):
        core[r][0] = core[r][-1] = "#"
    core[1][1] = core[1][-2] = "O"
    mid = w // 2
    core[2][mid - 1] = core[2][mid] = "U"
    for r in range(3, h):
        if r % 2:
            core[r][1] = core[r][-2] = "O"
        for c in (0, w - 1):
            if rnd.random() < 0.35:
                core[r][c] = "u"
    for _ in range(rnd.randint(1, 3)):
        core[rnd.randint(3, h - 1)][rnd.randint(2, w - 3)] = "u"
    doors = [("S", rnd.randint(2, w - 3)), (rnd.choice("WE"), rnd.randint(3, h - 1))]
    return dict(patch=_pad(core, doors, "f"))


def marsh(rnd):
    """Shallow marsh with reeds round its edge and deep pools in the middle."""
    w, h = rnd.randint(10, 15), rnd.randint(7, 10)
    outer, inner = _ellipse(h, w, rnd), _ellipse(h, w, rnd, 0.6)
    core = [[" "] * w for _ in range(h)]
    for r in range(h):
        for c in range(w):
            if not outer[r][c]:
                continue
            edge = any(not (0 <= r + dr < h and 0 <= c + dc < w and outer[r + dr][c + dc]) for dr, dc in STEPS)
            if edge and rnd.random() < 0.35:
                core[r][c] = "r"
            elif inner[r][c] and abs(r - h / 2) < h / 3 and abs(c - w / 2) < w / 3 and rnd.random() < 0.8:
                core[r][c] = "~"
            else:
                core[r][c] = "m"
    doors = [("N", w // 2), ("S", w // 2), ("W", h // 2), ("E", h // 2)]
    rnd.shuffle(doors)
    return dict(patch=_pad(core, doors[:rnd.randint(2, 3)], "m"))


# ------------------------------------------------------------ autumn landmarks
def manor(rnd):
    """Old Hollow Manor, with a jack-o'-lantern path up to its front door."""
    w, h = rnd.choice((13, 15, 17)), rnd.randint(4, 5)
    gc = w // 2 + 1
    p = [[" "] * (w + 2) for _ in range(h + 3)]
    for r in range(h):
        for c in range(w):
            p[r][c + 1] = "#"
    p[h - 1][gc] = "G"
    p[h - 1][0] = p[h - 1][w + 1] = "J"
    for r in (h, h + 1):
        p[r][gc - 1], p[r][gc], p[r][gc + 1] = "J", ":", "J"
    p[h + 2][gc] = "e"
    return dict(patch=p, goal=(h, gc), ghost=(h + 2, gc))


def corn_maze(rnd):
    """A twisty corn maze with a little clearing (and scarecrow) in the middle."""
    cw, chh = rnd.randint(7, 10), rnd.randint(5, 7)
    w, h = 2 * cw + 1, 2 * chh + 1
    core = [["Z"] * w for _ in range(h)]
    seen, stack = {(0, 0)}, [(0, 0)]
    core[1][1] = ":"
    while stack:
        y, x = stack[-1]
        nxt = [(y + dy, x + dx) for dy, dx in STEPS if 0 <= y + dy < chh and 0 <= x + dx < cw
               and (y + dy, x + dx) not in seen]
        if not nxt:
            stack.pop()
            continue
        ny, nx = rnd.choice(nxt)
        core[2 * ny + 1][2 * nx + 1] = core[y + ny + 1][x + nx + 1] = ":"
        seen.add((ny, nx))
        stack.append((ny, nx))
    for _ in range(cw * chh // 6):  # knock through a few walls so there's more than one way round
        r, c = rnd.randrange(1, h - 1), rnd.randrange(1, w - 1)
        if (r + c) % 2 and core[r][c] == "Z":
            core[r][c] = ":"
    mr, mc = h // 2 - 1, w // 2 - 2
    for r in range(mr, mr + 3):
        for c in range(mc, mc + 5):
            core[r][c] = "."
    core[mr + 1][mc + 2] = "C"
    doors = [("W", 2 * rnd.randrange(chh) + 1), ("E", 2 * rnd.randrange(chh) + 1)]
    if rnd.random() < 0.5:
        doors.append((rnd.choice("NS"), 2 * rnd.randrange(cw) + 1))
    return dict(patch=_pad(core, doors, ":"))


def graveyard(rnd):
    """An iron-fenced graveyard: rows of tombstones and a dead tree or two."""
    w, h = rnd.randint(14, 18), rnd.choice((7, 9))
    core = [[";"] * w for _ in range(h)]
    for c in range(w):
        core[0][c] = core[-1][c] = "I"
    for r in range(h):
        core[r][0] = core[r][-1] = "I"
    for r in range(1, h - 1, 2):
        for c in range(1, w - 1, 2):
            roll = rnd.random()
            core[r][c] = "R" if roll < 0.65 else "K" if roll < 0.75 else ";"
    doors = [("S", 2 * rnd.randrange(1, (w - 1) // 2)), (rnd.choice("WE"), 2 * rnd.randrange(1, (h - 1) // 2))]
    return dict(patch=_pad(core, doors, ";"), ghost=(h // 2 + 1, w // 2))


def pumpkin_patch(rnd):
    """A fenced pumpkin patch, with the prize-winning giant pumpkin."""
    w, h = rnd.choice((9, 11)), rnd.choice((7, 9))
    core = [["v"] * w for _ in range(h)]
    for c in range(w):
        core[0][c] = core[-1][c] = "F"
    for r in range(h):
        core[r][0] = core[r][-1] = "F"
    spots = [(r, c) for r in range(1, h - 1, 2) for c in range(1, w - 1, 2)]
    for r, c in spots:
        if rnd.random() < 0.8:
            core[r][c] = "P"
    (r1, c1), (r2, c2) = rnd.sample(spots, 2)
    core[r1][c1], core[r2][c2] = "W", "C"
    doors = [(rnd.choice("NS"), 2 * rnd.randrange(1, (w - 1) // 2)),
             (rnd.choice("WE"), 2 * rnd.randrange(1, (h - 1) // 2))]
    return dict(patch=_pad(core, doors[:rnd.randint(1, 2)], "v"))


def hay_farm(rnd):
    """A fenced farmyard dotted with hay bales and a scarecrow."""
    w, h = rnd.randint(11, 14), rnd.randint(8, 11)
    core = [["," if rnd.random() < 0.12 else "." for _ in range(w)] for _ in range(h)]
    for c in range(w):
        core[0][c] = core[-1][c] = "F"
    for r in range(h):
        core[r][0] = core[r][-1] = "F"
    inner = [(r, c) for r in range(2, h - 2) for c in range(2, w - 2)]
    for r, c in rnd.sample(inner, max(2, len(inner) // 8)):
        core[r][c] = "H"
    r, c = rnd.choice(inner)
    core[r][c] = "C"
    doors = [("N", rnd.randint(1, w - 2)), ("S", rnd.randint(1, w - 2)),
             ("W", rnd.randint(1, h - 2)), ("E", rnd.randint(1, h - 2))]
    rnd.shuffle(doors)
    return dict(patch=_pad(core, doors[:2], "."))


# ------------------------------------------------------------- lunar landmarks
def moon_base(rnd):
    """Moon Base Alpha, with an antenna-lined landing-pad path up to its airlock."""
    w, h = rnd.choice((13, 15, 17)), rnd.randint(4, 5)
    gc = w // 2 + 1
    p = [[" "] * (w + 2) for _ in range(h + 3)]
    for r in range(h):
        for c in range(w):
            p[r][c + 1] = "#"
    p[h - 1][gc] = "G"
    p[h - 1][0] = p[h - 1][w + 1] = "N"
    for r in (h, h + 1):
        p[r][gc - 1], p[r][gc], p[r][gc + 1] = "N", "f", "N"
    p[h + 2][gc] = "e"
    return dict(patch=p, goal=(h, gc))


def landing_site(rnd):
    """A plated landing pad with the old lander in the middle and rovers parked about."""
    w, h = rnd.randint(9, 11), rnd.randint(7, 8)
    core = [["f"] * w for _ in range(h)]
    core[h // 2][w // 2] = "L"
    for r, c in rnd.sample([(1, 1), (1, w - 2), (h - 2, 1), (h - 2, w - 2)], 2):
        core[r][c] = "V"
    doors = [("S", rnd.randint(2, w - 3)), (rnd.choice("WE"), rnd.randint(2, h - 3))]
    return dict(patch=_pad(core, doors, "f"))


def solar_farm(rnd):
    """Rows of solar arrays with aisles between them."""
    w, h = rnd.choice((9, 11)), rnd.choice((7, 9))
    core = [["." for _ in range(w)] for _ in range(h)]
    for r in range(1, h - 1, 2):
        for c in range(1, w - 1, 2):
            if rnd.random() < 0.85:
                core[r][c] = "A"
    doors = [(rnd.choice("NS"), 2 * rnd.randrange(1, (w - 1) // 2)),
             (rnd.choice("WE"), 2 * rnd.randrange(1, (h - 1) // 2))]
    return dict(patch=_pad(core, doors[:rnd.randint(1, 2)], "."))


def rover_depot(rnd):
    """A plated lot with a row of parked rovers and a couple of antennas."""
    w, h = rnd.randint(10, 13), rnd.randint(6, 8)
    core = [["f"] * w for _ in range(h)]
    for c in range(1, w - 1, 2):
        core[1][c] = "V"
    core[h - 2][1] = core[h - 2][w - 2] = "N"
    doors = [("S", rnd.randint(2, w - 3)), (rnd.choice("WE"), rnd.randint(3, h - 1))]
    return dict(patch=_pad(core, doors, "f"))


def crater(rnd):
    """A wide crater floor pocked with little craters."""
    w, h = rnd.randint(11, 15), rnd.randint(7, 9)
    shape = _ellipse(h, w, rnd, 0.1)
    core = [[("," if rnd.random() < 0.25 else ".") if shape[r][c] else " " for c in range(w)] for r in range(h)]
    doors = [("N", w // 2), ("S", w // 2), ("W", h // 2), ("E", h // 2)]
    rnd.shuffle(doors)
    return dict(patch=_pad(core, doors[:rnd.randint(2, 3)], "."))


# ------------------------------------------------------------ camp landmarks
def stadium(rnd):
    """The Grand Stadium, with a cone-lined path up to its tunnel gate."""
    w, h = rnd.choice((13, 15, 17)), rnd.randint(4, 5)
    gc = w // 2 + 1
    p = [[" "] * (w + 2) for _ in range(h + 3)]
    for r in range(h):
        for c in range(w):
            p[r][c + 1] = "#"
    p[h - 1][gc] = "G"
    p[h - 1][0] = p[h - 1][w + 1] = "P"
    for r in (h, h + 1):
        p[r][gc - 1], p[r][gc], p[r][gc + 1] = "C", ":", "C"
    p[h + 2][gc] = "e"
    return dict(patch=p, goal=(h, gc))


def cone_course(rnd):
    """A blue training mat with rows of cones to weave through."""
    w, h = rnd.choice((9, 11)), rnd.choice((7, 9))
    core = [["f"] * w for _ in range(h)]
    for r in range(1, h - 1, 2):
        for c in range(1, w - 1, 2):
            if rnd.random() < 0.85:
                core[r][c] = "C"
    doors = [(rnd.choice("NS"), 2 * rnd.randrange(1, (w - 1) // 2)),
             (rnd.choice("WE"), 2 * rnd.randrange(1, (h - 1) // 2))]
    return dict(patch=_pad(core, doors[:rnd.randint(1, 2)], "f"))


def tire_run(rnd):
    """A sandy obstacle course of stacked tires, with a water cooler at the start."""
    w, h = rnd.choice((9, 11, 13)), rnd.choice((7, 9))
    core = [["v"] * w for _ in range(h)]
    for r in range(1, h - 1, 2):
        for c in range(1, w - 1, 2):
            if rnd.random() < 0.7:
                core[r][c] = "Q"
    core[0][0] = "W"
    doors = [(rnd.choice("NS"), 2 * rnd.randrange(1, (w - 1) // 2)),
             (rnd.choice("WE"), 2 * rnd.randrange(1, (h - 1) // 2))]
    return dict(patch=_pad(core, doors, "v"))


def bleacher_yard(rnd):
    """A practice field with rows of bleachers along both sides and flagpoles at the corners."""
    w, h = rnd.randint(11, 14), rnd.randint(8, 10)
    core = [[("," if rnd.random() < 0.1 else ".") for _ in range(w)] for _ in range(h)]
    for c in range(w):
        core[0][c] = core[-1][c] = "B"
    core[1][0] = core[1][-1] = core[-2][0] = core[-2][-1] = "P"
    inner = [(r, c) for r in range(2, h - 2) for c in range(2, w - 2)]
    for r, c in rnd.sample(inner, max(2, len(inner) // 10)):
        core[r][c] = "C"
    doors = [("W", rnd.randint(3, h - 4)), ("E", rnd.randint(3, h - 4))]
    return dict(patch=_pad(core, doors, "."))


def lodge(rnd):
    """A camp lodge, just for scenery."""
    w, h = rnd.randint(5, 7), 3
    core = [["#"] * w for _ in range(h)]
    return dict(patch=_pad(core, [], "."))


# ------------------------------------------------------------ city landmarks
def grand_station(rnd):
    """The Grand Station, with a lamp-lined road up to its big arched doors."""
    w, h = rnd.choice((13, 15, 17)), rnd.randint(4, 5)
    gc = w // 2 + 1
    p = [[" "] * (w + 2) for _ in range(h + 3)]
    for r in range(h):
        for c in range(w):
            p[r][c + 1] = "#"
    p[h - 1][gc] = "G"
    p[h - 1][0] = p[h - 1][w + 1] = "N"
    for r in (h, h + 1):
        p[r][gc - 1], p[r][gc], p[r][gc + 1] = "N", ":", "N"
    p[h + 2][gc] = "e"
    return dict(patch=p, goal=(h, gc))


def airport(rnd):
    """An airport apron: tarmac with parked planes, a control tower and runway lights."""
    w, h = rnd.randint(11, 13), rnd.randint(7, 8)
    core = [["f"] * w for _ in range(h)]
    for c in range(2, w - 2, 4):
        core[h // 2 - 1][c] = "A"
    core[0][rnd.choice((0, w - 1))] = "L"
    for c in range(1, w - 1, 3):
        core[h - 1][c] = "N"
    doors = [("S", 2 + 3 * rnd.randrange((w - 3) // 3)), (rnd.choice("WE"), rnd.randint(2, h - 3))]
    return dict(patch=_pad(core, doors, "f"))


def train_yard(rnd):
    """Station platforms with long trains of cars waiting between them."""
    w, h = rnd.randint(11, 14), rnd.choice((7, 9))
    core = [["v"] * w for _ in range(h)]
    for r in range(1, h - 1, 3):
        for c in range(1, w - 1):
            core[r][c] = "V"
        core[r][rnd.choice((1, w - 2))] = "v"   # a gap between trains to slip through
    doors = [("W", h - 2), ("E", rnd.randint(2, h - 2))]
    return dict(patch=_pad(core, doors, "v"))


def bus_depot(rnd):
    """A parking lot with a row of buses and a bus stop by the gate."""
    w, h = rnd.randint(10, 13), rnd.randint(6, 8)
    core = [["f"] * w for _ in range(h)]
    for c in range(1, w - 1, 2):
        core[1][c] = "B"
    door = rnd.randint(2, w - 3)
    core[h - 2][door - 1 if door > 2 else door + 1] = "P"
    doors = [("S", door), (rnd.choice("WE"), rnd.randint(3, h - 1))]
    return dict(patch=_pad(core, doors, "f"))


def subway_plaza(rnd):
    """A paved plaza with subway entrances, bike racks and a taxi stand."""
    w, h = rnd.randint(10, 13), rnd.randint(7, 9)
    core = [["."] * w for _ in range(h)]
    core[1][1] = core[1][w - 2] = "W"
    for c in range(3, w - 3, 2):
        core[h - 2][c] = "C"
    core[2][w // 2] = core[3][w // 2] = "Q"
    doors = [("N", w // 2 + 1), ("S", 2), (rnd.choice("WE"), h // 2)]
    rnd.shuffle(doors)
    return dict(patch=_pad(core, doors[:2], "."))


THEMES = {
    # river: "v" runs top to bottom, "h" left to right; (min, max) width
    # decor: (solid props, what they stand beside, share of those spots to fill)
    "jungle": dict(river="v", river_w=(3, 4), goal=temple, landmarks=(shrine, marsh),
                   clearings=(15, 19), flowers=0.18, decor=("r", "~", 0.25)),
    "autumn": dict(river="h", river_w=(2, 3), goal=manor,
                   landmarks=(corn_maze, graveyard, pumpkin_patch, hay_farm),
                   clearings=(12, 16), flowers=0.15, decor=("PPJ", ":", 0.12)),
    "camp": dict(river="h", river_w=(2, 3), goal=stadium,
                 landmarks=(cone_course, tire_run, bleacher_yard, lodge),
                 clearings=(13, 17), flowers=0.18, decor=("CCW", ":", 0.08)),
    "city": dict(river="v", river_w=(2, 3), goal=grand_station,
                 landmarks=(airport, train_yard, bus_depot, subway_plaza),
                 clearings=(14, 18), flowers=0.15, decor=("PPC", ":", 0.08)),
    "lunar": dict(river="v", river_w=(2, 3), goal=moon_base,
                  landmarks=(landing_site, solar_farm, rover_depot, crater),
                  clearings=(14, 18), flowers=0.2, decor=("NV", ":", 0.06)),
}


class _Plan:
    def __init__(self, rnd, theme, solid):
        self.rnd, self.theme, self.solid = rnd, theme, solid
        self.g = [["T"] * COLS for _ in range(ROWS)]
        self.reserved = set()        # landmark tiles: trails and clearings keep out
        self.nodes = []              # points the trail network must join up
        self.ghosts = []
        self.goal = None             # the tile in front of the goal door

    @staticmethod
    def inside(r, c, m=1):
        return m <= r < ROWS - m and m <= c < COLS - m

    def walkable(self, r, c):
        return self.g[r][c] not in self.solid and self.g[r][c] != "G"

    # --------------------------------------------------------- big features
    def river(self):
        rnd, t = self.rnd, self.theme
        width = rnd.randint(*t["river_w"])
        across, along = (COLS, ROWS) if t["river"] == "v" else (ROWS, COLS)
        # a lazy meander: two slow waves, never jumping more than a tile at a time
        base = rnd.uniform(across * 0.35, across * 0.65 - width)
        waves = [(rnd.uniform(2, 5), rnd.uniform(0.06, 0.14), rnd.uniform(0, 2 * math.pi)),
                 (rnd.uniform(0.5, 1.5), rnd.uniform(0.2, 0.35), rnd.uniform(0, 2 * math.pi))]
        x = None
        for y in range(along):
            goal = round(base + sum(a * math.sin(y * f + ph) for a, f, ph in waves))
            x = goal if x is None else x + max(-1, min(1, goal - x))
            x = min(max(x, 3), across - 3 - width)
            for k in range(x, x + width):
                r, c = (y, k) if t["river"] == "v" else (k, y)
                self.g[r][c] = "~"

    def place(self, built, tries=400):
        patch = built["patch"]
        h, w = len(patch), len(patch[0])
        for _ in range(tries):
            r0, c0 = self.rnd.randint(1, ROWS - 1 - h), self.rnd.randint(1, COLS - 1 - w)
            if all(self.g[r][c] == "T" and (r, c) not in self.reserved
                   for r in range(r0 - 1, r0 + h + 1) for c in range(c0 - 1, c0 + w + 1)
                   if 0 <= r < ROWS and 0 <= c < COLS):
                break
        else:
            return False
        for r in range(h):
            for c in range(w):
                ch = patch[r][c]
                if ch == "e":
                    self.g[r0 + r][c0 + c] = ":"
                    self.nodes.append((r0 + r, c0 + c))
                elif ch != " ":
                    self.g[r0 + r][c0 + c] = ch
                    self.reserved.add((r0 + r, c0 + c))
        if "goal" in built:
            self.goal = (r0 + built["goal"][0], c0 + built["goal"][1])
        if "ghost" in built:
            self.ghosts.append((r0 + built["ghost"][0], c0 + built["ghost"][1]))
        return True

    def clearings(self):
        rnd = self.rnd
        centers = []
        want = rnd.randint(*self.theme["clearings"])
        for _ in range(want * 40):
            if len(centers) >= want:
                break
            r, c = rnd.randint(3, ROWS - 4), rnd.randint(3, COLS - 4)
            if self.g[r][c] != "T" or (r, c) in self.reserved or any(
                    abs(r - r2) + abs(c - c2) < 8 for r2, c2 in centers + [self.goal]):
                continue
            ry, rx = rnd.randint(2, 4), rnd.randint(2, 5)
            for rr in range(r - ry, r + ry + 1):
                for cc in range(c - rx, c + rx + 1):
                    d = ((rr - r) / (ry + 0.5)) ** 2 + ((cc - c) / (rx + 0.5)) ** 2
                    if (self.inside(rr, cc) and self.g[rr][cc] == "T" and (rr, cc) not in self.reserved
                            and d <= 1 - rnd.uniform(0, 0.3)):
                        self.g[rr][cc] = "," if rnd.random() < self.theme["flowers"] else "."
            centers.append((r, c))
        return centers

    # --------------------------------------------------------------- trails
    def trail(self, a, b, noise):
        """Cheapest 4-way path from a to b: trees cost more than open ground,
        existing trails are cheap to reuse, and rivers are crossed straight
        over (a bridge) rather than waded along."""
        across_ok = (0, 1) if self.theme["river"] == "v" else (1, 0)
        dist, prev = {a: 0.0}, {}
        heap = [(0.0, 0.0, a)]
        while heap:
            _, d, cur = heapq.heappop(heap)
            if cur == b:
                break
            if d > dist[cur]:
                continue
            r, c = cur
            for dr, dc in STEPS:
                nr, nc = r + dr, c + dc
                if not self.inside(nr, nc) or ((nr, nc) in self.reserved and (nr, nc) != b):
                    continue
                ch = self.g[nr][nc]
                if (ch == "~" or self.g[r][c] == "~") and (abs(dr), abs(dc)) != across_ok:
                    continue
                if ch == "~":
                    step = 9.0
                elif ch in ":=":
                    step = 0.5
                elif ch in ".,S":
                    step = 1.0
                elif ch == "T":
                    step = 1.4 + noise[nr][nc]
                else:
                    continue
                nd = d + step
                if nd < dist.get((nr, nc), math.inf):
                    dist[(nr, nc)], prev[(nr, nc)] = nd, cur
                    heapq.heappush(heap, (nd + 0.5 * (abs(nr - b[0]) + abs(nc - b[1])), nd, (nr, nc)))
        if b not in prev and a != b:
            return False
        cur = b
        while cur != a:
            r, c = cur
            if self.g[r][c] == "~":
                self.g[r][c] = "="
            elif self.g[r][c] in "T.,":
                self.g[r][c] = ":"
            cur = prev[cur]
        return True

    def connect(self):
        rnd = self.rnd
        noise = [[rnd.uniform(0, 1.6) for _ in range(COLS)] for _ in range(ROWS)]
        nodes = self.nodes

        def far(i, j):
            return math.dist(nodes[i], nodes[j])

        # minimum spanning tree over the nodes (Prim), plus a few extra links for loops
        linked, edges = {0}, []
        while len(linked) < len(nodes):
            i, j = min(((i, j) for i in linked for j in range(len(nodes)) if j not in linked),
                       key=lambda e: far(*e))
            linked.add(j)
            edges.append((i, j))
        for i in rnd.sample(range(len(nodes)), min(3, len(nodes))):
            others = sorted((j for j in range(len(nodes)) if j != i), key=lambda j: far(i, j))
            if len(others) > 1:
                edges.append((i, others[1]))
        edges.sort(key=lambda e: far(*e))
        for i, j in edges:
            if not self.trail(nodes[i], nodes[j], noise):
                return False
        # soften the trail edges with a little grass
        for r in range(ROWS):
            for c in range(COLS):
                if self.g[r][c] == ":":
                    for dr, dc in STEPS:
                        nr, nc = r + dr, c + dc
                        if (self.inside(nr, nc) and self.g[nr][nc] == "T" and (nr, nc) not in self.reserved
                                and rnd.random() < 0.2):
                            self.g[nr][nc] = "."
        return True

    # ----------------------------------------------------------- reachability
    def reach(self, start):
        seen = {start}
        todo = deque([start])
        while todo:
            r, c = todo.popleft()
            for dr, dc in STEPS:
                n = (r + dr, c + dc)
                if 0 <= n[0] < ROWS and 0 <= n[1] < COLS and n not in seen and self.walkable(*n):
                    seen.add(n)
                    todo.append(n)
        return seen

    def decorate(self, start, chars, near, chance):
        """Dot solid props (pumpkins, reeds...) on open grass beside `near` tiles,
        keeping only the ones that don't cut anything off."""
        rnd = self.rnd
        count = len(self.reach(start))
        spots = [(r, c) for r in range(1, ROWS - 1) for c in range(1, COLS - 1)
                 if self.g[r][c] == "." and (r, c) not in self.reserved
                 and any(self.g[r + dr][c + dc] in near for dr, dc in STEPS)]
        rnd.shuffle(spots)
        for r, c in spots[:int(len(spots) * chance)]:
            if math.dist((r, c), start) < 3 or (self.goal and math.dist((r, c), self.goal) < 2):
                continue
            self.g[r][c] = rnd.choice(chars)
            now = len(self.reach(start))
            if now != count - 1:
                self.g[r][c] = "."
            else:
                count = now


def _spread(rnd, cands, n, fixed):
    """Pick n of cands, each as far as it can be from the others (and from fixed)."""
    picks = []
    best = {p: min((math.dist(p, f) for f in fixed), default=math.inf) for p in cands}
    for _ in range(n):
        if not best:
            return None
        top = max(best.values())
        p = rnd.choice([q for q, d in best.items() if d >= top - 0.5])
        picks.append(p)
        del best[p]
        for q in best:
            best[q] = min(best[q], math.dist(p, q))
    return picks


def _attempt(rnd, theme, solid, n_relics, n_challenges, n_chests, n_groves):
    plan = _Plan(rnd, theme, solid)
    plan.river()
    if not plan.place(theme["goal"](rnd)):
        return None
    for build in theme["landmarks"]:
        if not plan.place(build(rnd)):
            return None
    centers = plan.clearings()
    if len(centers) < n_groves + 2:
        return None
    # camp is the clearing farthest from the goal door
    start = max(centers, key=lambda p: math.dist(p, plan.goal))
    plan.g[start[0]][start[1]] = "S"
    plan.nodes = [start] + plan.nodes + [p for p in centers if p != start]
    if not plan.connect():
        return None
    plan.decorate(start, *theme["decor"])
    plan.decorate(start, "T", ".,", 0.03)  # a few lone trees break up the clearings

    seen = plan.reach(start)
    if plan.goal not in seen or not all(n in seen for n in plan.nodes):
        return None
    g = plan.g
    for r in range(ROWS):  # grass nobody can get to grows back into forest
        for c in range(COLS):
            if (r, c) not in seen and (r, c) not in plan.reserved and g[r][c] in ".,:":
                g[r][c] = "T"

    # secret groves: leafy canopy over some of the clearings, away from camp and the goal
    canopy = [["."] * COLS for _ in range(ROWS)]
    banned = {p for p in plan.reserved if g[p[0]][p[1]] in "#G"}
    groves = []
    for center in rnd.sample([p for p in centers if p != start], len(centers) - 1):
        if len(groves) == n_groves:
            break
        if math.dist(center, start) < 7 or math.dist(center, plan.goal) < 5:
            continue
        gid = chr(ord("a") + len(groves))
        ry, rx = rnd.randint(3, 4), rnd.randint(4, 6)
        cells = [(r, c) for r in range(center[0] - ry, center[0] + ry + 1)
                 for c in range(center[1] - rx, center[1] + rx + 1)
                 if 0 < r < ROWS - 1 and 0 < c < COLS - 1 and canopy[r][c] == "." and (r, c) not in banned
                 and ((r - center[0]) / (ry + 0.5)) ** 2 + ((c - center[1]) / (rx + 0.5)) ** 2 < 1
                 and all(canopy[r + dr][c + dc] in (".", gid) for dr, dc in STEPS)]
        hidden = [p for p in cells if p in seen and g[p[0]][p[1]] in GROUND]
        if len(hidden) < 4:
            continue
        for r, c in cells:
            canopy[r][c] = gid
        groves.append(hidden)
    if len(groves) < n_groves:
        return None

    # treasure chests hide in groves; the one nearest camp holds the treasure map
    chests = [rnd.choice(cells) for cells in rnd.sample(groves, n_chests)]
    for r, c in chests:
        g[r][c] = "$"
    map_chest = min(chests, key=lambda p: math.dist(p, start))

    # dig sites spread out over the open ground
    cands = [p for p in seen if g[p[0]][p[1]] in GROUND and math.dist(p, start) >= 4
             and math.dist(p, plan.goal) >= 2]
    sites = _spread(rnd, cands, n_relics + n_challenges, [start, *chests])
    if sites is None:
        return None
    rnd.shuffle(sites)
    relics = list(range(n_relics))
    rnd.shuffle(relics)
    site_relic = dict(zip(sites[:n_relics], relics))
    challenge_sites = {p: i for i, p in enumerate(sites[n_relics:])}
    for r, c in site_relic:
        g[r][c] = "D"
    for r, c in challenge_sites:
        g[r][c] = "!"
    return dict(map=["".join(row) for row in g], canopy=["".join(row) for row in canopy],
                site_relic=site_relic, challenge_sites=challenge_sites, map_chest=map_chest,
                ghosts=plan.ghosts)


def generate(key, seed, solid, n_relics, n_challenges, n_chests=2, n_groves=8):
    """A brand-new map for world `key`, the same every time for the same seed."""
    rnd = random.Random(seed)
    for _ in range(200):
        layout = _attempt(rnd, THEMES[key], solid, n_relics, n_challenges, n_chests, n_groves)
        if layout:
            return layout
    raise RuntimeError(f"couldn't lay out a {key} map from seed {seed}")
