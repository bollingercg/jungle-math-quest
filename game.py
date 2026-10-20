"""Jungle Relic Quest - a pixel-art math adventure for 4th graders.

Explore the jungle (or spooky Autumn Hollow) as an archaeologist, dig at the
X marks, and answer math questions (division, perimeter, area, radius &
diameter, measurement units, times-as-many & equations, factors & multiples)
to unearth the lost relics.
Find them all to open the Lost Temple (or the Old Hollow Manor)!
"""
import json
import math
import os
import random
import sys
import warnings

import pygame

import art
import autumn
import diagrams
import sky
import sound
from art import C, PAL, TILE, TOPIC_COLOR
from questions import CHALLENGE_TOPIC, TOPIC_INFO, TOPICS, check, feedback, make_questions
from worlds import WORLDS

W, H = 1280, 720
LW, LH = 320, 180
SCALE = 4
MAP_Y = 20                 # low-res y where the map starts (HUD above)
QUESTIONS_PER_SITE = 3
FINAL_QUESTIONS = 5

VIEW_H = LH - MAP_Y        # low-res height of the scrolling map view
CHEST_STARS = 2
MINI_ALPHA = 200           # treasure map opacity (0-255)
# foreground leaves drifting over the map, nearest last:
# (parallax = how many times faster than the ground they slide, opacity, branches, crown radius, pixel scale)
# Layers are interlaced in depth, each with its own opacity; lots of branches at
# low opacity keep the cover thick without hiding the ground.
LEAF_LAYERS = [(1.15, 61, 60, (2, 4), 1),
               (1.35, 105, 60, (3, 6), 1),
               (1.55, 83, 40, (3, 5), 1),
               (1.8, 127, 22, (4, 6), 2),
               (2.2, 44, 8, (4, 7), 3)]
# leaf border round the map view (low-res px): solid for ~1/2", then fading to
# 55% see-through by ~1"
LEAF_FRAME_SOLID, LEAF_FRAME_FADE, LEAF_FRAME_ALPHA = 15, 30, 115
MINI_PAD, MINI_HEAD, MINI_FOOT = 16, 44, 34   # treasure map frame: side padding, title, legend

SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "save.json")

INK = C["ink"]
WHITE = (255, 255, 255)
GOLD = PAL["Y"]
PRAISE = ["Great digging!", "You got it!", "Awesome, explorer!", "Brilliant!",
          "Super smart!", "Treasure-tastic!", "Way to go!", "Perfect!"]

STAR_ROWS = [
    ".....Y.....",
    "....YYY....",
    "YYYYYWYYYYY",
    ".YYYYWYYYy.",
    "..YYYYYYy..",
    "..YYYyYYy..",
    ".YYy...yYy.",
    ".Yy.....yy.",
]

# ------------------------------------------------------------------- text
_fonts, _text_cache = {}, {}


def render(text, size, color, px=1):
    key = (text, size, color, px)
    img = _text_cache.get(key)
    if img is None:
        if size not in _fonts:
            _fonts[size] = pygame.font.Font(None, size)
        img = _fonts[size].render(text, False, color)
        if px > 1:
            img = pygame.transform.scale(img, (img.get_width() * px, img.get_height() * px))
        if len(_text_cache) > 3000:
            _text_cache.clear()
        _text_cache[key] = img
    return img


def draw_text(surf, text, size, color, pos, anchor="topleft", px=1, shadow=None):
    img = render(text, size, color, px)
    r = img.get_rect(**{anchor: pos})
    if shadow:
        off = max(2, px)
        surf.blit(render(text, size, shadow, px), r.move(off, off))
    surf.blit(img, r)
    return r


def wrap(text, size, width, px=1):
    if size not in _fonts:
        _fonts[size] = pygame.font.Font(None, size)
    f = _fonts[size]
    lines = []
    for para in text.split("\n"):
        line = ""
        for word in para.split(" "):
            test = f"{line} {word}".strip()
            if f.size(test)[0] * px <= width or not line:
                line = test
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


def draw_wrapped(surf, text, size, color, x, y, width, px=1, gap=4, shadow=None):
    for line in wrap(text, size, width, px):
        r = draw_text(surf, line, size, color, (x, y), px=px, shadow=shadow)
        y += r.height + gap
    return y


def chunky_box(surf, rect, fill, border=INK, b=4, light=None):
    """Blocky UI box on the hi-res screen (borders snap to the 4px pixel grid)."""
    r = pygame.Rect(rect)
    pygame.draw.rect(surf, border, r)
    pygame.draw.rect(surf, fill, r.inflate(-2 * b, -2 * b))
    if light:
        pygame.draw.rect(surf, light, (r.x + b, r.y + b, r.w - 2 * b, b))


# -------------------------------------------------------------- particles
class Particles:
    def __init__(self):
        self.items = []

    def burst(self, x, y, n=40, colors=None, speed=2.5):
        colors = colors or [PAL[c] for c in "YRBGMCOP"]
        for _ in range(n):
            a = random.uniform(0, 2 * math.pi)
            v = random.uniform(0.5, speed)
            self.items.append([x, y, math.cos(a) * v, math.sin(a) * v - 1.2,
                               random.choice(colors), random.randint(30, 70)])

    def update(self):
        for p in self.items:
            p[0] += p[2]
            p[1] += p[3]
            p[3] += 0.08
            p[5] -= 1
        self.items = [p for p in self.items if p[5] > 0]

    def draw(self, low):
        for x, y, _, _, col, _ in self.items:
            pygame.draw.rect(low, col, (int(x), int(y), 2, 2))


# ------------------------------------------------------------------ saves
def read_saves():
    """Saved games, one per world key ({} if there's no save file yet)."""
    try:
        with open(SAVE_FILE) as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def write_saves(data):
    tmp = SAVE_FILE + ".tmp"   # write then swap, so a crash can't leave half a save
    try:
        with open(tmp, "w") as f:
            json.dump(data, f)
        os.replace(tmp, SAVE_FILE)
    except OSError:
        return False
    return True


# --------------------------------------------------------------- challenge
class Challenge:
    def __init__(self, topic, level, n, site=None):
        self.topic, self.site = topic, site
        self.questions = make_questions(topic, level, n)
        self.i = 0
        self.first_try = 0
        self.missed = 0              # questions that ran out of tries
        self.new_question()

    def new_question(self):
        self.input = ""
        self.tries = 0
        self.state = "ask"           # ask -> right | reveal
        self.show_hint = False
        self.shake = 0
        self.praise = random.choice(PRAISE)
        self.note = ""               # what was wrong with the last answer (list answers)
        self.ruled_out = set()       # choice buttons already tried

    @property
    def max_tries(self):
        # a yes / no question would give the answer away on the second try
        return 1 if len(self.q.choices) == 2 else 2

    @property
    def q(self):
        return self.questions[self.i]

    @property
    def done(self):
        return self.i >= len(self.questions)


# -------------------------------------------------------------------- game
class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Jungle Relic Quest")
        self.screen = pygame.display.set_mode((W, H), pygame.SCALED)
        # open the window at 90% of the desktop, keeping the 16:9 shape
        dw, dh = pygame.display.get_desktop_sizes()[0]
        k = 0.9 * min(dw / W, dh / H)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            window = pygame.Window.from_display_module()
        window.size = (round(W * k), round(H * k))
        window.position = pygame.WINDOWPOS_CENTERED
        self.low = pygame.Surface((LW, LH))
        self.clock = pygame.time.Clock()
        sound.init()

        self.player_frames = [art.sprite(f) for f in art.PLAYER_FRAMES]
        self.star = art.sprite(STAR_ROWS)
        self.ghost = art.sprite(autumn.GHOST)
        self.ghost.set_alpha(190)
        self.particles = Particles()
        self.t = 0.0
        self.next_animal = 2.0         # seconds until the next animal call
        self.level = 1
        self.scene = "title"
        self.buttons = []
        self._world_assets = {}
        self.saves = read_saves()
        self.saved_flash = 0.0         # seconds left to show "Game saved!"
        self.set_world(0)

    def set_world(self, i):
        """Switch to WORLDS[i], building (once) everything drawn from its art."""
        self.world_i = i % len(WORLDS)
        w = self.w = WORLDS[self.world_i]
        if w.key not in self._world_assets:
            A = w.art
            backdrop = pygame.Surface((LW, LH))
            A.backdrop(backdrop)
            self._world_assets[w.key] = dict(
                guide=art.sprite(w.guide_rows),
                grove_icon=art.sprite(w.grove_icon),
                relic_imgs=[art.sprite(w.relic_rows[k]) for k, _, _ in w.relics],
                challenge_imgs=[art.sprite(w.relic_rows[k]) for k, _ in w.challenge_relics],
                water=[A.water_tile(f) for f in range(5)],
                bridge=[A.bridge_tile(f) for f in range(5)],
                vignette=art.vignette(LW, VIEW_H, w.vignette, w.shadow),
                clouds=[art.cloud_shadow(s, color=w.shadow) for s in range(1, 7)],
                player_shadow=art.blob_shadow(12, 4, color=w.shadow),
                leaf_layers=[(pygame.transform.scale_by(
                    art.leaf_cover(LW * 2 // px, VIEW_H * 2 // px, A.CROWNS, A.FRUIT, n, seed=k * 11 + 3,
                                   radius=size), px),
                    parallax, alpha) for k, (parallax, alpha, n, size, px) in enumerate(LEAF_LAYERS)],
                leaf_frame=art.leaf_frame(LW, VIEW_H, A.CROWNS, A.FRUIT, LEAF_FRAME_SOLID, LEAF_FRAME_FADE,
                                          seed=7, fade_alpha=LEAF_FRAME_ALPHA),
                backdrop=backdrop,
            )
        self.__dict__.update(self._world_assets[w.key])
        self.lay_out(w.seed)
        self.reset()

    def lay_out(self, seed):
        """Give the world its map for this game (a new random one for each new
        game, see World.generate) and build the shading and canopies drawn from it."""
        w, A = self.w, self.w.art
        if seed != w.seed:
            w.generate(seed)
        self.shading = art.map_shading(w.map, w.shadow, w.sun, walls=w.walls)
        self.canopies = {gid: A.canopy([(r, c) for r, row in enumerate(w.canopy)
                                        for c, ch in enumerate(row) if ch == gid], ord(gid))
                         for gid in w.groves}

    # ---------------------------------------------------------- state
    def reset(self):
        w = self.w
        self.found = [False] * len(w.relics)
        self.challenge_found = [False] * len(w.challenge_relics)
        self.site_stars = {}
        self.groves_found = set()
        self.chests_open = set()
        self.has_map = False
        self.map_open = False
        self.canopy_fade = {gid: 1.0 for gid in w.groves}   # 1 = leaves fully covering
        self.stars = 0
        self.answered = 0
        self.right_first = 0
        self.px, self.py = w.start
        self.pos = [self.px * TILE, self.py * TILE]
        self.moving = None             # (from, to, progress)
        self.facing = 1
        self.walk = 0
        self.bubble = (f"Hi! I'm {w.guide}! Walk to the X marks with the ARROW KEYS "
                       f"and dig up all {len(w.relics)} lost relics. Then the {w.goal} will open! "
                       f"Psst... {len(w.groves)} {w.secret}s hide under {w.secret_cover}. Find them all!")
        self.bubble_time = 9.0
        self.challenge = None
        self.relic_shown = None
        if w.critters == "leaves":
            colors = autumn.FALLEN
            n = 16
        else:
            colors = [PAL["M"], PAL["Y"], PAL["C"], PAL["O"]]
            n = 7
        self.critters = [[random.uniform(0, LW), random.uniform(MAP_Y, LH), random.uniform(0, 6),
                          random.choice(colors)] for _ in range(n)]
        self.bats = []                 # [x, y, speed, phase] flying across the autumn sky
        self.sky = sky.Sky((0, MAP_Y, LW, VIEW_H), w.weather)
        self.next_bats = 4.0
        self.build_map()

    @property
    def gate_open(self):
        return all(self.found)

    def site_done(self, pos):
        if pos in self.w.challenge_sites:
            return self.challenge_found[self.w.challenge_sites[pos]]
        return self.found[self.w.site_relic[pos]]

    def site_topic(self, pos):
        if pos in self.w.challenge_sites:
            return CHALLENGE_TOPIC
        return self.w.relics[self.w.site_relic[pos]][2]

    def site_id(self, pos):
        """("relic" | "challenge", index) for a dig site position."""
        if pos in self.w.challenge_sites:
            return ["challenge", self.w.challenge_sites[pos]]
        return ["relic", self.w.site_relic[pos]]

    def site_pos(self, kind, i):
        sites = self.w.challenge_sites if kind == "challenge" else self.w.site_relic
        return next(p for p, j in sites.items() if j == i)

    @property
    def has_progress(self):
        return bool(self.stars or any(self.found) or any(self.challenge_found)
                    or self.groves_found or self.chests_open)

    def save_game(self):
        """Remember this world's progress so the player can CONTINUE later."""
        self.saves[self.w.key] = dict(
            level=self.level,
            found=self.found,
            challenge_found=self.challenge_found,
            relic_stars=[[*self.site_id(p), n] for p, n in self.site_stars.items()],
            groves=sorted(self.groves_found),
            chest_ids=sorted(self.w.chests.index(p) for p in self.chests_open),
            size=[self.w.cols, self.w.rows],
            seed=self.w.seed,
            has_map=self.has_map,
            stars=self.stars,
            answered=self.answered,
            right_first=self.right_first,
            pos=[self.px, self.py],
            facing=self.facing,
        )
        if write_saves(self.saves):
            self.saved_flash = 2.0

    def autosave(self):
        """Save on the way out, unless this is a brand-new game that hasn't
        done anything yet (so it can't wipe out an older save)."""
        if self.scene in ("map", "challenge", "relic") and self.has_progress:
            self.save_game()

    def delete_save(self):
        if self.saves.pop(self.w.key, None) is not None:
            write_saves(self.saves)

    def load_game(self):
        """Pick up this world's saved game. Returns False if the save is unusable."""
        w, d = self.w, self.saves.get(self.w.key)
        try:
            self.level = d["level"] if d["level"] in (1, 2) else 1
            seed = d.get("seed")  # saves from before maps were random have none: the hand-drawn map
            if not (seed is None or type(seed) is int):
                raise ValueError("bad map seed")
            self.lay_out(seed)
            self.reset()
            found, challenge_found = [bool(v) for v in d["found"]], [bool(v) for v in d["challenge_found"]]
            # new relics are added at the end: an older save just hasn't found them yet
            found += [False] * (len(w.relics) - len(found))
            if len(found) != len(w.relics) or len(challenge_found) != len(w.challenge_relics):
                raise ValueError("save doesn't match this world")
            self.found, self.challenge_found = found, challenge_found
            self.groves_found = set(d["groves"]) & set(w.groves)
            self.has_map = bool(d["has_map"])
            self.stars, self.answered, self.right_first = d["stars"], d["answered"], d["right_first"]
            # a save from before the world grew has old map positions: keep the relics,
            # stars and map, but start from camp and let its chests be found again
            if d.get("size") == [w.cols, w.rows]:
                self.chests_open = {w.chests[i] for i in d["chest_ids"]}
                self.site_stars = {self.site_pos(kind, i): n for kind, i, n in d["relic_stars"]}
                px, py = d["pos"]
                if w.map[py][px] not in w.solid:
                    self.px, self.py = px, py
                    self.pos = [px * TILE, py * TILE]
            self.facing = -1 if d.get("facing") == -1 else 1
        except (KeyError, TypeError, ValueError, IndexError):
            self.reset()
            return False
        self.build_map()
        left = len(w.relics) - sum(self.found)
        self.say(f"Welcome back, explorer! {left} relic{'s' if left != 1 else ''} left to find."
                 + (" Press M for your treasure map." if self.has_map else ""), 5)
        return True

    def build_map(self):
        w, A = self.w, self.w.art
        s = pygame.Surface((w.width, w.height))
        for r, row in enumerate(w.map):
            for c, ch in enumerate(row):
                seed = r * 37 + c * 11
                if ch in "D!":
                    done = self.site_done((r, c))
                    tile = (A.dug_tile if done else A.dig_tile)(seed, self.site_topic((r, c)),
                                                                 A.ground_for(r, c, w.map))
                    if ch == "!" and not done:
                        art.star_mark(tile)
                else:
                    tile = A.map_tile(ch, r, c, w.map, seed)
                s.blit(tile, (c * TILE, r * TILE))
        self.map_surf = s
        # treasure map: one blocky pixel per tile, inked in parchment-map colors
        mini = pygame.transform.smoothscale(s, (w.cols, w.rows))
        for r, row in enumerate(w.map):
            for c, ch in enumerate(row):
                avg = pygame.Color(mini.get_at((c, r)))
                if ch in ":=":
                    col = (200, 145, 80)
                elif ch == "~":
                    col = avg.lerp((60, 130, 235), 0.7)
                elif ch == "m":  # shallow marsh: watery, but lighter than deep water
                    col = avg.lerp((110, 175, 190), 0.55)
                elif ch in w.walls:
                    col = (115, 105, 125)
                elif ch in w.solid:
                    col = avg.lerp((30, 40, 30), 0.45)
                else:
                    col = avg.lerp((245, 230, 185), 0.6)
                mini.set_at((c, r), col)
        # as big as fits in the map view under the HUD
        room_w, room_h = W - 64 - 2 * MINI_PAD, H - MAP_Y * SCALE - 24 - MINI_HEAD - MINI_FOOT - MINI_PAD
        self.mini_tile = min(room_w // w.cols, room_h // w.rows)
        self.mini_map = pygame.transform.scale_by(mini, self.mini_tile)

    # ------------------------------------------------------------ loop
    def run(self):
        while True:
            dt = self.clock.tick(60) / 1000
            self.t += dt
            self.saved_flash = max(0.0, self.saved_flash - dt)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    self.autosave()
                    pygame.quit()
                    sys.exit()
                if e.type == pygame.KEYDOWN and e.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                    continue
                if e.type == pygame.KEYDOWN and e.key == pygame.K_m and self.scene == "map":
                    self.toggle_treasure_map()
                    continue
                if e.type == pygame.KEYDOWN and e.key == pygame.K_s:
                    on = sound.toggle_animals()
                    if self.scene == "map":
                        self.say(f"{self.w.animal_label} {'ON!' if on else 'OFF.'}", 2)
                    continue
                getattr(self, f"event_{self.scene}")(e)
            getattr(self, f"update_{self.scene}", lambda dt: None)(dt)
            if self.scene != "map":
                sound.rain(0)
            self.update_animals(dt)
            self.particles.update()
            self.draw()
            pygame.display.flip()

    def toggle_treasure_map(self):
        if self.has_map:
            self.map_open = not self.map_open
            sound.play("click")
        elif self.bubble_time < 0.5:
            self.say("You don't have a map yet... maybe one is tucked inside a treasure chest!", 3)

    def update_animals(self, dt):
        """Every so often a critter calls out from the woods."""
        if self.scene not in ("title", "map"):
            return
        self.next_animal -= dt
        if self.next_animal <= 0:
            sound.animal(volume=random.uniform(0.4, 0.9), pool=self.w.animals)
            self.next_animal = random.uniform(5, 11)

    def draw(self):
        self.buttons = []
        getattr(self, f"draw_{self.scene}")()

    def blit_low(self):
        self.particles.draw(self.low)
        pygame.transform.scale(self.low, (W, H), self.screen)

    def clicked_button(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for rect, action in self.buttons:
                if rect.collidepoint(e.pos):
                    return action
        return None

    def button(self, rect, label, fill, action, size=34, enabled=True):
        r = pygame.Rect(rect)
        hover = enabled and r.collidepoint(pygame.mouse.get_pos())
        fill = fill if enabled else (150, 150, 170)
        chunky_box(self.screen, r.move(0, 4), INK)
        chunky_box(self.screen, r.move(0, -2 if hover else 0), fill, light=WHITE)
        draw_text(self.screen, label, size, INK, r.move(0, -2 if hover else 0).center, "center", px=1)
        if enabled:
            self.buttons.append((r, action))

    # ----------------------------------------------------------- title
    def event_title(self, e):
        action = self.clicked_button(e)
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_1, pygame.K_KP1):
            action = 1
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_2, pygame.K_KP2):
            action = 2
        if e.type == pygame.KEYDOWN and e.key == pygame.K_c and self.w.key in self.saves:
            action = "continue"
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_q):
            action = "quit"
        if e.type == pygame.KEYDOWN and e.key == pygame.K_LEFT:
            action = "prev"
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_RIGHT, pygame.K_TAB):
            action = "next"
        if action in ("prev", "next"):
            sound.play("click")
            self.set_world(self.world_i + (1 if action == "next" else -1))
            return
        if action == "quit":
            pygame.quit()
            sys.exit()
        if action == "continue":
            sound.play("dig")
            if self.load_game():
                self.scene = "map"
            else:
                self.delete_save()
                sound.play("bump")
        if action in (1, 2):
            sound.play("dig")
            self.level = action
            self.lay_out(random.getrandbits(32))   # a brand-new map every game
            self.reset()
            self.scene = "map"

    def draw_title(self):
        self.low.blit(self.backdrop, (0, 0))
        bob = int(math.sin(self.t * 3) * 2)
        p = pygame.transform.scale_by(self.player_frames[int(self.t * 3) % 2], 3)
        self.low.blit(p, (40, 96 + bob))
        tk = pygame.transform.flip(pygame.transform.scale_by(self.guide, 3), True, False)
        self.low.blit(tk, (232, 100 - bob))
        for i, img in enumerate(self.relic_imgs):
            a = self.t * 0.8 + i * 2 * math.pi / len(self.relic_imgs)
            self.low.blit(img, (152 + math.cos(a) * 150 - 6, 90 + math.sin(a) * 84 - 6))
        self.blit_low()

        w = self.w
        back, front = w.title_colors
        draw_text(self.screen, w.title, 52, INK, (W // 2 + 8, 78), "center", px=2)
        draw_text(self.screen, w.title, 52, back, (W // 2 + 4, 74), "center", px=2)
        draw_text(self.screen, w.title, 52, front, (W // 2, 70), "center", px=2)
        # world picker
        self.button((292, 128, 72, 84), "<", (255, 238, 150), "prev", 48)
        self.button((916, 128, 72, 84), ">", (255, 238, 150), "next", 48)
        chunky_box(self.screen, (376, 128, 528, 84), (255, 240, 195), light=WHITE)
        draw_text(self.screen, f"World {self.world_i + 1} of {len(WORLDS)}:  {w.name.upper()}", 36, INK,
                  (W // 2, 156), "center")
        draw_text(self.screen, w.tagline, 28, (110, 60, 20), (W // 2, 190), "center")

        chunky_box(self.screen, (372, 228, 536, 382), (40, 30, 80), b=4)
        save = self.saves.get(w.key)
        if save:
            relics = sum(bool(v) for v in save.get("found", []))
            rank = "Expert" if save.get("level") == 2 else "Explorer"
            self.button((412, 244, 456, 64), f"C  -  CONTINUE  ({rank}, {relics}/{len(w.relics)} relics)",
                        (120, 210, 255), "continue", 30)
            draw_text(self.screen, "or start a new game:", 30, WHITE, (W // 2, 334), "center")
            self.button((412, 352, 456, 60), "1  -  EXPLORER  (easier)", (40, 235, 140), 1, 34)
            self.button((412, 424, 456, 60), "2  -  EXPERT  (harder)", (255, 150, 30), 2, 34)
            self.button((462, 500, 356, 56), "QUIT  (Esc)", (200, 190, 220), "quit", 32)
        else:
            draw_text(self.screen, "Choose your rank:", 38, WHITE, (W // 2, 258), "center")
            self.button((412, 286, 456, 76), "1  -  EXPLORER  (easier)", (40, 235, 140), 1, 36)
            self.button((412, 378, 456, 76), "2  -  EXPERT  (harder)", (255, 150, 30), 2, 36)
            self.button((462, 470, 356, 64), "QUIT  (Esc)", (200, 190, 220), "quit", 34)
        draw_text(self.screen, "World: LEFT / RIGHT   Answer: type numbers + ENTER   Sounds: S", 26,
                  (200, 220, 255), (W // 2, 580), "center")
        draw_text(self.screen, "  *  ".join(TOPIC_INFO[t][0].replace("Times As Many & ", "") for t in TOPICS),
                  26, WHITE, (W // 2, 650), "center", shadow=INK)

    # ------------------------------------------------------------- map
    def event_map(self, e):
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
            self.autosave()
            self.scene = "title"
        elif e.type == pygame.KEYDOWN and e.key == pygame.K_w:
            self.sky.next_weather()
            sound.play("click")
        elif e.type == pygame.KEYDOWN and e.key == pygame.K_t:
            self.sky.skip_time()
            sound.play("click")

    def update_map(self, dt):
        self.bubble_time -= dt
        self.update_critters(dt)
        self.sky.update(dt, tuple(int(v) for v in self.camera_target()))

        # leaves part while the explorer is underneath, then close up again
        inside = self.grove_here()
        for gid, fade in self.canopy_fade.items():
            goal = 0.25 if gid == inside else 1.0
            step = dt * 3
            self.canopy_fade[gid] = min(goal, fade + step) if fade < goal else max(goal, fade - step)

        if self.moving:
            (fx, fy), (tx, ty), prog = self.moving
            prog += dt * 7
            if prog >= 1:
                self.moving = None
                self.px, self.py = tx, ty
                self.pos = [tx * TILE, ty * TILE]
                self.arrive()
            else:
                self.moving = ((fx, fy), (tx, ty), prog)
                self.pos = [(fx + (tx - fx) * prog) * TILE, (fy + (ty - fy) * prog) * TILE]
            return

        keys = pygame.key.get_pressed()
        dx = keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]
        dy = keys[pygame.K_DOWN] - keys[pygame.K_UP]
        if dx:
            dy = 0
        if not (dx or dy):
            return
        if dx:
            self.facing = dx
        tx, ty = self.px + dx, self.py + dy
        ch = self.w.map[ty][tx]
        if ch == "G" and self.gate_open:
            self.moving = ((self.px, self.py), (tx, ty), 0.0)
        elif ch == "G":
            if self.bubble_time < 0.5:
                sound.play("bump")
                found = sum(self.found)
                self.say(f"The {self.w.goal} door is locked tight! You have {found} of "
                         f"{len(self.w.relics)} relics. Find them all to open it!", 4)
        elif ch not in self.w.solid:
            self.moving = ((self.px, self.py), (tx, ty), 0.0)
            self.walk += 1

    def update_critters(self, dt):
        """Butterflies flutter about the jungle; autumn leaves drift down on the
        breeze while bats now and then flap across the sky."""
        if self.w.critters == "leaves":
            for leaf in self.critters:
                leaf[2] += dt
                leaf[0] = (leaf[0] + 0.25 + math.sin(leaf[2] * 1.7) * 0.5) % LW
                leaf[1] += 0.3 + 0.15 * math.sin(leaf[2] * 0.9)
                if leaf[1] > LH:
                    leaf[1] = MAP_Y
            self.next_bats -= dt
            if self.next_bats <= 0:
                y, d = random.uniform(MAP_Y + 10, LH - 30), random.choice((-1, 1))
                self.bats = [[(-10 if d > 0 else LW + 10) - d * k * 9, y + random.uniform(-8, 8),
                              d * random.uniform(1.0, 1.5), random.uniform(0, 6)]
                             for k in range(random.randint(1, 3))]
                self.next_bats = random.uniform(9, 16)
            for bat in self.bats:
                bat[0] += bat[2]
                bat[3] += dt
                bat[1] += math.sin(bat[3] * 4) * 0.4
            return
        for b in self.critters:
            b[2] += dt
            b[0] += math.cos(b[2] * 0.7) * 0.4
            b[1] += math.sin(b[2] * 1.3) * 0.3
            b[0] %= LW
            b[1] = min(max(b[1], MAP_Y + 4), LH - 4)

    def camera_target(self):
        """Low-res top-left of the map view, centered on the explorer and kept on the map."""
        x = min(max(self.pos[0] + TILE / 2 - LW / 2, 0), self.w.width - LW)
        y = min(max(self.pos[1] + TILE / 2 - VIEW_H / 2, 0), self.w.height - VIEW_H)
        return [x, y]

    def under_leaves(self, r, c):
        """True if (r, c) is hidden under grove leaves that haven't parted."""
        gid = self.w.canopy[r][c]
        return gid != "." and self.canopy_fade[gid] > 0.5

    def grove_here(self):
        """Grove id of the tile the explorer is (mostly) standing on, if any."""
        return self.w.grove_at.get((round(self.pos[1] / TILE), round(self.pos[0] / TILE)))

    def say(self, text, secs=4.0):
        self.bubble, self.bubble_time = text, secs

    def arrive(self):
        w = self.w
        here = (self.py, self.px)
        ch = w.map[self.py][self.px]
        grove = w.grove_at.get(here)
        progressed = False
        if grove and grove not in self.groves_found:
            progressed = True
            self.groves_found.add(grove)
            n = len(self.groves_found)
            sound.play("correct")
            leaf_colors = [PAL[c] for c in "GgYC"] if w.critters == "butterflies" else autumn.FALLEN
            self.burst_at_player(30, leaf_colors)
            if n == len(w.groves):
                self.say(f"Amazing! You found all {n} {w.secret}s! Nothing can hide from you!", 5)
            else:
                self.say(f"{w.secret_found} That's {n} of {len(w.groves)}.", 3.5)
        if ch == "$" and here not in self.chests_open:
            progressed = True
            self.chests_open.add(here)
            self.stars += CHEST_STARS
            sound.play("relic")
            self.burst_at_player(60)
            if here == w.map_chest:
                self.has_map = True
                self.say(f"{w.chest_found} You earned {CHEST_STARS} bonus stars AND a TREASURE MAP! "
                         "Press M to look at it, and M again to put it away.", 7)
            else:
                self.say(f"{w.chest_found} You earned {CHEST_STARS} bonus stars!", 4)
        elif ch in "D!" and not self.site_done(here):
            sound.play("dig")
            self.challenge = Challenge(self.site_topic(here), self.level, QUESTIONS_PER_SITE, site=here)
            self.scene = "challenge"
        elif ch == "G":
            sound.play("dig")
            self.challenge = Challenge(None, self.level, FINAL_QUESTIONS)
            self.scene = "challenge"
        if progressed:
            self.save_game()

    def burst_at_player(self, n, colors=None):
        cx, cy = self.camera_target()
        self.particles.burst(self.pos[0] - cx + 8, self.pos[1] - cy + MAP_Y + 6, n, colors)

    def draw_map(self):
        low = self.low
        low.fill(INK)
        cx, cy = (int(v) for v in self.camera_target())
        ox, oy = -cx, MAP_Y - cy          # world -> low-res screen offset
        low.set_clip((0, MAP_Y, LW, VIEW_H))
        low.blit(self.map_surf, (ox, oy))
        w, A = self.w, self.w.art
        c0, c1 = cx // TILE, min(w.cols, (cx + LW) // TILE + 1)
        r0, r1 = cy // TILE, min(w.rows, (cy + VIEW_H) // TILE + 1)
        visible = [(r, c, w.map[r][c]) for r in range(r0, r1) for c in range(c0, c1)]
        f = int(self.t * 4) % 5
        for r, c, ch in visible:
            x, y = c * TILE + ox, r * TILE + oy
            if ch == "~":
                low.blit(self.water[(f + c) % 5], (x, y))
            elif ch == "=":
                low.blit(self.bridge[f], (x, y))
            elif ch == "G":
                low.blit(A.gate_tile(self.gate_open, self.t), (x, y))
            elif ch == "$":
                low.blit(A.chest_tile((r, c) in self.chests_open, r * 7 + c), (x, y))
        for layer in self.shading:
            low.blit(layer, (ox, oy))
        lights = []                       # (center, radius, color) that shine brighter after dark
        for r, c, ch in visible:
            x, y = c * TILE + ox, r * TILE + oy
            if self.under_leaves(r, c):
                pass
            elif ch == "G":
                lights.append(((x + 8, y + 9), 30, GOLD if self.gate_open else (255, 200, 120)))
            elif ch in "D!" and not self.site_done((r, c)):
                lights.append(((x + 8, y + 9), 18, TOPIC_COLOR[self.site_topic((r, c))]))
            elif ch == "$" and (r, c) not in self.chests_open:
                lights.append(((x + 8, y + 9), 16, GOLD))
            elif ch in w.glows:
                lights.append(((x + 8, y + 10), 30, w.glows[ch]))
            if ch == "G" and self.gate_open:
                pulse = 0.8 + 0.2 * math.sin(self.t * 6)
                art.glow(low, (x + 8, y + 9), 22, GOLD, pulse)
                art.sparkle(low, x + 2, y + 2, self.t * 5, GOLD)
                art.sparkle(low, x + 13, y + 6, self.t * 5 + 2, GOLD)
            elif ch in "D!" and not self.site_done((r, c)):
                pulse = 0.55 + 0.45 * math.sin(self.t * 3 + c)
                art.glow(low, (x + 8, y + 9), 14 if ch == "!" else 10, TOPIC_COLOR[self.site_topic((r, c))], pulse)
                art.sparkle(low, x + 13, y + 3, self.t * 4 + c, WHITE)
                if ch == "!":
                    art.sparkle(low, x + 3, y + 13, self.t * 4 + c + 2, GOLD)
            elif ch == "$" and (r, c) not in self.chests_open:
                art.glow(low, (x + 8, y + 9), 10, GOLD, 0.6 + 0.4 * math.sin(self.t * 4))
            elif ch in w.glows:  # candle-lit jack-o'-lanterns flicker
                flicker = 0.7 + 0.2 * math.sin(self.t * 9 + c * 1.7) + 0.1 * math.sin(self.t * 23 + r)
                art.glow(low, (x + 8, y + 10), 14, w.glows[ch], flicker)

        moving = self.moving is not None
        frame = self.player_frames[(int(self.t * 8) % 2) if moving else 0]
        if self.facing < 0:
            frame = pygame.transform.flip(frame, True, False)
        x, y = int(self.pos[0]) + ox, int(self.pos[1]) + oy
        low.blit(self.player_shadow, (x + 3, y + 13))
        low.blit(frame, (x + 1, y - 3))
        for k, (gr, gc) in enumerate(getattr(w, "ghosts", ())):  # friendly ghosts haunt the manor and graveyard
            t = self.t + k * 2.3
            gx = gc * TILE + math.sin(t * 0.6) * 72
            gy = gr * TILE + math.sin(t * 2.1) * 4
            ghost = self.ghost if math.cos(t * 0.6) > 0 else pygame.transform.flip(self.ghost, True, False)
            low.blit(ghost, (int(gx) + ox, int(gy) + oy))

        # the jungle canopy sits above everything on the ground, explorer included
        for gid, (img, (gx, gy)) in self.canopies.items():
            img.set_alpha(int(255 * self.canopy_fade[gid]))
            low.blit(img, (gx + ox, gy + oy))
            if gid not in self.groves_found and self.canopy_fade[gid] > 0.9:
                # now and then a glint peeks through the leaves of an undiscovered grove
                iw, ih = img.get_size()
                phase = (self.t * 0.5 + ord(gid) * 0.37) % 3
                if phase < 0.6:
                    art.sparkle(low, gx + ox + iw // 2, gy + oy + ih // 2, phase * 5, PAL["Y"])
        self.draw_critters(low)
        clouds = self.sky.levels["clouds"]
        for k, cloud in enumerate(self.clouds * 3):  # cloud shadows drift across the map
            extra = k >= len(self.clouds)            # cloudy weather brings two more sets
            if extra and clouds < 0.01:
                break
            cw, ch_ = cloud.get_size()
            span = w.width + cw
            wx = (self.t * (6 + 2 * (k % 3)) + k * span / (len(self.clouds) * (3 if extra else 1))) % span - cw
            wy = (k * 83 + 10 + (k // len(self.clouds)) * 41) % (w.height - ch_ // 2) - ch_ // 3
            cloud.set_alpha(int(45 * clouds) if extra else 45)
            low.blit(cloud, (int(wx) + ox, int(wy) + oy))
        for cloud in self.clouds:
            cloud.set_alpha(45)

        # weather and the time of day (looks only: the explorer isn't slowed down by any of it)
        self.sky.draw_ground(low, cx)
        self.draw_leaf_cover(low, cx, cy)
        low.blit(self.leaf_frame, (0, MAP_Y))
        self.sky.draw_light(low)
        night = self.sky.darkness
        if night > 0.05:
            for center, radius, color in lights:
                art.glow(low, center, radius, color, night * 0.9)
            lantern = (int(self.pos[0]) + ox + 8, int(self.pos[1]) + oy + 6)
            art.glow(low, lantern, 26, (255, 210, 140), night * 0.8)  # the explorer's lantern
        self.sky.draw_air(low)
        low.blit(self.vignette, (0, MAP_Y))
        low.set_clip(None)
        self.blit_low()
        self.draw_hud()
        draw_text(self.screen, self.sky.label, 26, WHITE, (16, H - 12), "bottomleft", shadow=INK)
        if self.saved_flash > 0:
            draw_text(self.screen, "Game saved!", 30, WHITE, (W - 20, H - 16), "bottomright", shadow=INK)
        if self.map_open:
            self.draw_treasure_map()
        if self.bubble_time > 0:
            self.draw_map_bubble(self.bubble)

    def draw_treasure_map(self):
        """Semi-transparent overview of the whole world, marking every relic still buried."""
        w, T = self.w, self.mini_tile
        mw, mh = self.mini_map.get_size()
        pad, head, foot = MINI_PAD, MINI_HEAD, MINI_FOOT
        overlay = pygame.Surface((mw + 2 * pad, mh + head + foot + pad), pygame.SRCALPHA)
        chunky_box(overlay, overlay.get_rect(), (240, 215, 160), border=(110, 60, 20), b=6)
        mx, my = pad, head
        overlay.blit(self.mini_map, (mx, my))
        pygame.draw.rect(overlay, (110, 60, 20), (mx - 2, my - 2, mw + 4, mh + 4), 2)

        def center(r, c):
            return mx + c * T + T // 2, my + r * T + T // 2

        pulse = int(self.t * 3) % 2
        for (r, c), _ in list(w.site_relic.items()) + list(w.challenge_sites.items()):
            if self.site_done((r, c)):
                continue
            x, y = center(r, c)
            k = T // 2 + pulse
            for width, col in ((8, INK), (4, TOPIC_COLOR[self.site_topic((r, c))])):
                pygame.draw.line(overlay, col, (x - k, y - k), (x + k, y + k), width)
                pygame.draw.line(overlay, col, (x - k, y + k), (x + k, y - k), width)
            if (r, c) in w.challenge_sites:
                overlay.blit(self.star, self.star.get_rect(center=(x + 9, y - 9)))
        for r, row in enumerate(w.map):
            for c, ch in enumerate(row):
                x, y = center(r, c)
                if ch == "$" and (r, c) not in self.chests_open:
                    pygame.draw.rect(overlay, INK, (x - 5, y - 4, 10, 9))
                    pygame.draw.rect(overlay, GOLD, (x - 3, y - 2, 6, 5))
                elif ch == "G":
                    pygame.draw.rect(overlay, GOLD if self.gate_open else INK, (x - T, y - T, 2 * T, 2 * T), 3)
        # you are here: the explorer, blinking
        if int(self.t * 4) % 4:
            x = mx + self.pos[0] / TILE * T + T // 2
            y = my + self.pos[1] / TILE * T + T // 2
            pygame.draw.circle(overlay, INK, (x, y), 9)
            pygame.draw.circle(overlay, WHITE, (x, y), 7)
            pygame.draw.circle(overlay, PAL["R"], (x, y), 5)

        left = len(w.relics) - sum(self.found)
        bonus = len(w.challenge_relics) - sum(self.challenge_found)
        title = f"TREASURE MAP  -  {left} relic{'s' if left != 1 else ''} left"
        if bonus:
            title += f"  +  {bonus} challenge relic{'s' if bonus != 1 else ''}"
        draw_text(overlay, title, 34, INK, (overlay.get_width() // 2, head // 2 + 4), "center")
        draw_text(overlay, "X = dig site     Gold box = treasure     Red dot = you     M = close map", 24,
                  (110, 60, 20), (overlay.get_width() // 2, my + mh + foot // 2 + 2), "center")
        overlay.set_alpha(MINI_ALPHA)
        view_mid = (MAP_Y * SCALE + H) // 2
        self.screen.blit(overlay, overlay.get_rect(center=(W // 2, view_mid)))

    def draw_leaf_cover(self, low, cx, cy):
        """Five see-through layers of leaves close to the 'camera'. They slide faster
        than the ground as the view follows the explorer (the nearer one fastest),
        and sway a little in the breeze."""
        for k, (img, parallax, alpha) in enumerate(self.leaf_layers):
            tw, th = img.get_size()
            sway = (k + 1) * 1.5
            x = int(-(cx * parallax + math.sin(self.t * 0.7 + k) * sway)) % tw
            y = int(-(cy * parallax + math.sin(self.t * 0.45 + k * 2) * sway * 0.5)) % th
            img.set_alpha(alpha)
            for bx in (x - tw, x):
                for by in (y - th, y):
                    low.blit(img, (bx, MAP_Y + by))

    def draw_critters(self, low):
        if self.w.critters == "leaves":
            for lx, ly, ph, col in self.critters:
                x, y = int(lx), int(ly)
                tilt = int(ph * 3) % 2  # leaves tumble as they fall
                low.set_at((x, y), col)
                low.set_at((x + 1, y + tilt), col)
                low.set_at((x + 1 - tilt, y + 1), col)
            for bx, by, _, ph in self.bats:
                x, y = int(bx), int(by)
                flap = -1 if int(ph * 10) % 2 else 1
                pygame.draw.rect(low, INK, (x - 1, y, 3, 2))
                for dx in (-1, 1):
                    low.set_at((x + 2 * dx, y - flap), INK)
                    low.set_at((x + 3 * dx, y - flap), INK)
                    low.set_at((x + 4 * dx, y), INK)
                low.set_at((x, y), (255, 80, 60))  # little red eyes
            return
        for bx, by, ph, col in self.critters:
            wing = int(ph * 8) % 2
            low.set_at((int(bx), int(by)), INK)
            low.set_at((int(bx) - 1, int(by) - wing), col)
            low.set_at((int(bx) + 1, int(by) - wing), col)

    def draw_hud(self):
        s = self.screen
        pygame.draw.rect(s, (40, 30, 80), (0, 0, W, MAP_Y * SCALE))
        pygame.draw.rect(s, GOLD, (0, MAP_Y * SCALE - 4, W, 4))
        for i, img in enumerate(self.relic_imgs):
            big = pygame.transform.scale_by(img, 3)
            x = 12 + i * 44
            chunky_box(s, (x, 10, 42, 58), (70, 55, 120) if self.found[i] else (25, 20, 45),
                       border=TOPIC_COLOR[self.w.relics[i][2]])
            if self.found[i]:
                s.blit(big, big.get_rect(center=(x + 21, 39)))
            else:
                draw_text(s, "?", 32, (90, 80, 140), (x + 21, 39), "center")
        legend = [("Division", "division"), ("Perimeter", "perimeter"), ("Area", "area"),
                  ("Radius", "radius"), ("Units", "units"), ("Equations", "equations"),
                  ("Factors", "factors")]
        x = 12 + len(self.relic_imgs) * 44 + 8
        for col in range(4):             # 4 columns, each as wide as its longest name
            names = legend[col::4]
            for row, (name, topic) in enumerate(names):
                y = 14 + row * 30
                pygame.draw.rect(s, TOPIC_COLOR[topic], (x, y + 4, 12, 12))
                draw_text(s, name, 22, WHITE, (x + 16, y + 1))
            x += 16 + max(render(n, 22, WHITE).get_width() for n, _ in names) + 10
        s.blit(pygame.transform.scale_by(self.star, 3), (1022, 8))
        draw_text(s, f"x {self.stars}", 34, WHITE, (1064, 12))
        s.blit(pygame.transform.scale_by(self.grove_icon, 3), (1026, 46))
        draw_text(s, f"{len(self.groves_found)}/{len(self.w.groves)}", 34, self.w.grove_color, (1064, 48))
        draw_text(s, "EXPERT" if self.level == 2 else "EXPLORER", 24, (200, 220, 255), (W - 16, 6), "topright")
        draw_text(s, "M: map   Esc: menu" if self.has_map else "Esc: menu", 20, (150, 140, 200),
                  (W - 16, 62), "topright")
        for i, img in enumerate(self.challenge_imgs):  # bonus Challenge Relic slots
            box = pygame.Rect(W - 94 + i * 40, 26, 36, 34)
            chunky_box(s, box, (70, 55, 120) if self.challenge_found[i] else (25, 20, 45),
                       border=TOPIC_COLOR[CHALLENGE_TOPIC], b=3)
            if self.challenge_found[i]:
                big = pygame.transform.scale_by(img, 2)
                s.blit(big, big.get_rect(center=box.center))
            else:
                draw_text(s, "?", 26, GOLD, box.center, "center")

    def draw_map_bubble(self, text):
        s = self.screen
        top = self.pos[1] - self.camera_target()[1] >= VIEW_H / 2 - TILE / 2
        box = pygame.Rect(140, 100 if top else H - 140, W - 280, 120)
        chunky_box(s, box, (255, 240, 195), light=WHITE)
        tk = pygame.transform.scale_by(self.guide, 5)
        s.blit(tk, (box.x - 70, box.y + 20))
        draw_wrapped(s, text, 32, INK, box.x + 24, box.y + 18, box.w - 48)

    # ------------------------------------------------------- challenge
    def submit(self):
        ch = self.challenge
        if ch.state != "ask":
            self.next_question()
            return
        if not ch.input.strip():
            return
        right = check(ch.q, ch.input)
        if right is None:            # can't read it: show how to write it, no penalty
            ch.shake = 0.4
            sound.play("bump")
            ch.note = ("Write each pair like 4 × 5 (press X for ×), with commas between pairs."
                       if ch.q.kind == "pairs" else "Type numbers with commas between them.")
            return
        ch.note = ""
        if right:
            ch.state = "right"
            if ch.tries == 0:
                ch.first_try += 1
                self.right_first += 1
            self.answered += 1
            sound.play("correct")
            self.particles.burst(200, 90, 50)
        else:
            ch.tries += 1
            ch.shake = 0.4
            sound.play("wrong")
            if ch.q.kind == "choice":
                ch.ruled_out.add(ch.input)
            if ch.tries < ch.max_tries:
                ch.show_hint = True
                ch.note = feedback(ch.q, ch.input)
                if ch.q.kind not in ("list", "pairs"):   # a long list is kept, to fix up
                    ch.input = ""
            else:
                ch.state = "reveal"
                ch.missed += 1
                self.answered += 1

    def next_question(self):
        ch = self.challenge
        ch.i += 1
        if not ch.done:
            ch.new_question()
            return
        if ch.site is not None and ch.missed:
            # the relic stays buried until every question is answered right
            self.scene = "map"
            self.save_game()
            self.say(f"So close! You missed {ch.missed} question{'s' if ch.missed != 1 else ''}, "
                     "so the relic is still buried. Step off and back on to dig again!", 6)
            return
        self.stars += ch.first_try
        if ch.site is not None:
            self.site_stars[ch.site] = ch.first_try
            if ch.site in self.w.challenge_sites:
                idx = self.w.challenge_sites[ch.site]
                self.challenge_found[idx] = True
                self.relic_shown = ("challenge", idx)
            else:
                idx = self.w.site_relic[ch.site]
                self.found[idx] = True
                self.relic_shown = ("relic", idx)
            self.build_map()
            self.scene = "relic"
            self.save_game()
            sound.play("relic")
            self.particles.burst(160, 80, 120, speed=3.5)
        else:
            self.scene = "victory"
            self.delete_save()   # quest complete: the next game starts fresh
            sound.play("gate")
            self.particles.burst(160, 70, 200, speed=4)

    def event_challenge(self, e):
        ch, q = self.challenge, self.challenge.q
        listy = q.kind in ("list", "pairs")
        action = self.clicked_button(e)
        if e.type == pygame.KEYDOWN:
            key = e.unicode.lower()
            if e.key == pygame.K_ESCAPE:
                action = "leave"
            elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER) or (e.key == pygame.K_SPACE and not listy):
                action = "go"
            elif e.key == pygame.K_BACKSPACE:
                action = "del"
            elif e.key == pygame.K_h:
                action = "hint"
            elif q.kind == "choice":
                if key.isdigit() and 1 <= int(key) <= len(q.choices):
                    action = ("pick", q.choices[int(key) - 1])
                else:
                    action = next((("pick", c) for c in q.choices if key and c[0] == key), None)
            elif listy and (key == "," or e.key == pygame.K_SPACE):
                action = "sep"
            elif q.kind == "pairs" and key in ("x", "*"):
                action = "times"
            elif key.isdigit():
                action = key
        if action is None:
            return
        asking = ch.state == "ask"
        if action == "leave":
            self.scene = "map"
            self.say("No worries! Come back to this dig site whenever you're ready.", 3)
        elif action == "go":
            self.submit()
        elif action == "hint" and asking:
            ch.show_hint = True
            sound.play("click")
        elif isinstance(action, tuple):
            if asking and action[1] not in ch.ruled_out:
                ch.input = action[1]
                self.submit()
        elif asking and action == "del":
            # a separator (", " or " × ") goes in one press
            ch.input = ch.input.rstrip()[:-1].rstrip() if ch.input.endswith(" ") else ch.input[:-1]
            sound.play("click")
        elif asking and action in ("sep", "times"):
            text = ch.input.rstrip()
            if text and text[-1].isdigit():
                ch.input = text + (", " if action == "sep" else " × ")
                sound.play("click")
        elif asking and len(action) == 1 and action.isdigit() and q.kind != "choice" \
                and len(ch.input) < (5 if q.kind == "number" else 60):
            ch.input += action
            sound.play("click")

    def update_challenge(self, dt):
        ch = self.challenge
        ch.shake = max(0.0, ch.shake - dt)

    def bubble_text(self):
        ch, q = self.challenge, self.challenge.q
        if ch.state == "right":
            return f"{ch.praise}  {q.explain}"
        if ch.state == "reveal":
            return f"Good try! The answer is {q.answer_text}{' ' + q.unit if q.unit else ''}.  {q.explain}"
        if ch.tries:
            return f"Not quite - try again! {ch.note + ' ' if ch.note else ''}HINT: {q.hint}"
        if ch.note:
            return ch.note
        if ch.show_hint:
            return f"HINT: {q.hint}"
        return TOPIC_INFO[q.topic][1]

    def draw_challenge(self):
        ch, q = self.challenge, self.challenge.q
        low = self.low
        reveal = ch.show_hint or ch.state != "ask"
        topic_col = TOPIC_COLOR[ch.topic]

        # low-res layer
        low.blit(self.backdrop, (0, 0))
        pygame.draw.rect(low, INK, (0, 0, LW, 19))
        pygame.draw.rect(low, topic_col, (0, 0, LW, 17))
        art.stone_panel(low, (3, 21, 154, 98), fill=C["parch"], border=C["parch_d"])
        art.stone_panel(low, (40, 121, 117, 57), fill=C["parch"], border=C["parch_d"])
        art.stone_panel(low, (160, 21, 157, 157))
        bob = int(math.sin(self.t * 4) * 1.5) if ch.state == "right" else 0
        low.blit(pygame.transform.scale_by(self.guide, 2), (2, 138 + bob))
        labels = diagrams.draw(low, q.diagram, reveal, self.t)
        self.blit_low()

        s = self.screen
        title = TOPIC_INFO[q.topic][0].upper() if ch.topic else f"{self.w.goal.upper()} FINAL CHALLENGE"
        draw_text(s, ("DIG SITE: " if ch.topic else "") + title, 30, INK, (24, 34), "midleft", px=2)
        draw_text(s, f"Question {ch.i + 1} of {len(ch.questions)}", 36, INK, (W - 24, 34), "midright")
        for lab in labels:
            draw_text(s, lab["text"], lab["size"], lab["color"], lab["pos"], lab["anchor"])

        # Professor Tuki's speech bubble
        draw_text(s, f"{self.w.guide} says:", 24, (120, 60, 20), (182, 500))
        draw_wrapped(s, self.bubble_text(), 28, INK, 182, 528, 434, gap=3)

        # question (long story problems get a smaller font so they stay above the answer)
        size = next(sz for sz in (40, 34, 30)
                    if len(wrap(q.prompt, sz, 580)) * (render("Ag", sz, INK).get_height() + 8) <= 170
                    or sz == 30)
        draw_wrapped(s, q.prompt, size, INK, 668, 108, 580, gap=8)

        asking = ch.state == "ask"
        sx = int(math.sin(ch.shake * 60) * 10) if ch.shake else 0
        if q.kind == "choice":
            self.draw_choices(sx)
        else:
            self.draw_answer_box(sx)
        if ch.state == "right":
            draw_text(s, "CORRECT!", 34, (0, 150, 60), (W - 40, 310), "bottomright", px=1)

        # side column: list separators, hint, stars, leave
        y = 412
        if q.kind in ("list", "pairs"):
            self.button((1020, y, 104, 58), ",", (255, 238, 150), "sep", 48, asking)
            if q.kind == "pairs":
                self.button((1136, y, 104, 58), "×", (255, 238, 150), "times", 44, asking)
            y += 66
        self.button((1020, y, 220, 58), "HINT (H)", (120, 210, 255), "hint", 32,
                    asking and not ch.show_hint)
        draw_text(s, "Stars here:", 26, INK, (1024, y + 80))
        for k in range(ch.first_try):
            s.blit(pygame.transform.scale_by(self.star, 3), (1024 + k * 40, y + 108))
        if not asking and y == 412:
            draw_text(s, "Press ENTER", 28, INK, (1024, 580))
        self.button((1020, 610, 220, 50), "Leave (Esc)", (200, 190, 220), "leave", 26)

    def draw_answer_box(self, sx):
        """Typed answers: one number, or a list of numbers / factor pairs, plus the keypad."""
        ch, q, s = self.challenge, self.challenge.q, self.screen
        listy = q.kind in ("list", "pairs")
        box = pygame.Rect(668 + sx, 316, 572 if listy else 320, 76)
        fill = {"right": (150, 255, 160), "reveal": (255, 220, 150)}.get(ch.state, WHITE)
        chunky_box(s, box, fill)
        shown = q.answer_text if ch.state == "reveal" else ch.input
        cursor = "_" if ch.state == "ask" and int(self.t * 2) % 2 == 0 else ""
        if listy:
            room = box.w - 36
            size = 40 if render(shown + "_", 40, INK).get_width() <= room else 32
            while shown and render(shown + "_", size, INK).get_width() > room:
                shown = shown[1:]        # very long lists: show the end you're typing
            draw_text(s, shown + cursor, size, INK, (box.x + 18, box.centery), "midleft")
            tip = ("Pairs like 4 × 5 (X key for ×), commas between pairs. Any order!"
                   if q.kind == "pairs" else "Use commas (or SPACE) between numbers. Any order!")
            draw_text(s, tip, 24, (110, 60, 20), (box.x + 4, box.bottom + 2))
        else:
            draw_text(s, shown + cursor, 40, INK, (box.x + 18, box.centery), "midleft", px=2)
            draw_text(s, q.unit, 40, INK, (box.right + 14, box.centery), "midleft")

        asking = ch.state == "ask"
        keys = ["7", "8", "9", "4", "5", "6", "1", "2", "3", "del", "0", "go"]
        for k, key in enumerate(keys):
            r, c = divmod(k, 3)
            rect = (668 + c * 112, 420 + r * 64, 104, 56) if listy else (668 + c * 112, 412 + r * 66, 104, 58)
            if key == "go":
                label = "NEXT" if not asking else "GO!"
                self.button(rect, label, (40, 235, 140), "go", 34)
            elif key == "del":
                self.button(rect, "DEL", (255, 120, 120), "del", 30, asking)
            else:
                self.button(rect, key, (255, 238, 150), key, 44, asking)

    def draw_choices(self, sx):
        """Yes / no and prime / composite / neither: one big button per answer."""
        ch, q, s = self.challenge, self.challenge.q, self.screen
        asking = ch.state == "ask"
        n, gap = len(q.choices), 16
        bw = (572 - gap * (n - 1)) // n
        for k, c in enumerate(q.choices):
            rect = pygame.Rect(668 + k * (bw + gap) + sx, 316, bw, 80)
            label, size = c.upper(), 44 if n == 2 else 34
            if asking:
                self.button(rect, label, (255, 238, 150), ("pick", c), size, c not in ch.ruled_out)
            else:                    # show the right answer in green
                fill = (150, 255, 160) if c == q.answer else (150, 150, 170)
                chunky_box(s, rect.move(0, 4), INK)
                chunky_box(s, rect, fill, light=WHITE)
                draw_text(s, label, size, INK, rect.center, "center")
        keys = " / ".join(c[0].upper() for c in q.choices)
        draw_text(s, f"Click an answer, or press {keys}", 26, (110, 60, 20), (668, 410))
        if not asking:
            self.button((668, 490, 328, 70), "NEXT  (Enter)", (40, 235, 140), "go", 36)

    # ----------------------------------------------------------- relic
    def event_relic(self, e):
        go = (e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)) \
            or self.clicked_button(e)
        if go:
            self.scene = "map"
            if self.relic_shown[0] == "challenge":
                got = sum(self.challenge_found)
                self.say(f"A Challenge Relic! That's {got} of {len(self.challenge_found)}. "
                         "Remainders are no match for you!", 4)
            elif self.gate_open:
                sound.play("gate")
                self.say(f"WOW! You found all {len(self.w.relics)} relics! The {self.w.goal} door is OPEN! "
                         f"{self.w.goal_hint}", 8)
            else:
                left = len(self.w.relics) - sum(self.found)
                self.say(f"{left} more relic{'s' if left != 1 else ''} to find! Keep exploring!", 3)

    def draw_rays(self, cx, cy, colors):
        self.low.fill(colors[1])
        n = 16
        for k in range(n):
            a0 = self.t * 0.6 + k * 2 * math.pi / n
            a1 = a0 + math.pi / n
            pygame.draw.polygon(self.low, colors[k % 2], [
                (cx, cy), (cx + 400 * math.cos(a0), cy + 400 * math.sin(a0)),
                (cx + 400 * math.cos(a1), cy + 400 * math.sin(a1))])

    def draw_relic(self):
        kind, idx = self.relic_shown
        challenge = kind == "challenge"
        if challenge:
            name, topic, img = self.w.challenge_relics[idx][1], CHALLENGE_TOPIC, self.challenge_imgs[idx]
            site = next(p for p, i in self.w.challenge_sites.items() if i == idx)
        else:
            _, name, topic = self.w.relics[idx]
            img = self.relic_imgs[idx]
            site = next(p for p, i in self.w.site_relic.items() if i == idx)
        self.draw_rays(160, 80, [TOPIC_COLOR[topic], (255, 245, 180)])
        img = pygame.transform.scale_by(img, 6)
        bob = int(math.sin(self.t * 3) * 3)
        self.low.blit(img, img.get_rect(center=(160, 80 + bob)))
        art.sparkle(self.low, 120, 50, self.t * 5, WHITE)
        art.sparkle(self.low, 205, 110, self.t * 5 + 2, WHITE)
        self.blit_low()
        s = self.screen
        chunky_box(s, (240, 520, 800, 180), (255, 240, 195), light=WHITE)
        draw_text(s, "YOU FOUND A CHALLENGE RELIC!" if challenge else "YOU FOUND A RELIC!", 40,
                  (255, 90, 40), (W // 2, 40), "midtop", px=2, shadow=INK)
        draw_text(s, f"The {name}!", 48, INK, (W // 2, 560), "center")
        got = self.site_stars.get(site, 0)
        draw_text(s, f"Stars earned: {got} of {QUESTIONS_PER_SITE}", 32, INK, (W // 2, 606), "center")
        tally = (f"Challenge relics: {sum(self.challenge_found)} / {len(self.challenge_found)}" if challenge
                 else f"Relics: {sum(self.found)} / {len(self.w.relics)}")
        draw_text(s, f"{tally}      Press ENTER to keep exploring", 28, (110, 60, 20), (W // 2, 650), "center")
        self.buttons.append((s.get_rect(), "go"))

    # --------------------------------------------------------- victory
    def event_victory(self, e):
        if (e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_KP_ENTER)) \
                or self.clicked_button(e):
            self.scene = "title"

    def update_victory(self, dt):
        if random.random() < 0.08:
            self.particles.burst(random.randint(20, 300), random.randint(20, 100), 30)

    def draw_victory(self):
        self.draw_rays(160, 70, [(255, 222, 0), (255, 150, 30)])
        step = (LW - 16) / len(self.relic_imgs)
        for i, img in enumerate(self.relic_imgs):
            big = pygame.transform.scale_by(img, 2)
            x = 8 + i * step + step / 2
            y = 106 + (i % 2) * 9 + int(math.sin(self.t * 3 + i) * 3)  # staggered so they fit
            self.low.blit(big, big.get_rect(center=(x, y)))
        p = pygame.transform.scale_by(self.player_frames[0], 3)
        self.low.blit(p, (60, 20))
        tk = pygame.transform.flip(pygame.transform.scale_by(self.guide, 3), True, False)
        self.low.blit(tk, (210, 26))
        self.blit_low()
        s = self.screen
        draw_text(s, "MASTER ARCHAEOLOGIST!", 48, GOLD, (W // 2, 70), "center", px=2, shadow=INK)
        chunky_box(s, (240, 536, 800, 176), (255, 240, 195), light=WHITE)
        draw_text(s, f"You opened the {self.w.goal} and found all {len(self.w.relics)} relics!", 34, INK,
                  (W // 2, 568), "center")
        draw_text(s, f"Stars: {self.stars}     Right on the first try: {self.right_first} of {self.answered}",
                  30, INK, (W // 2, 604), "center")
        draw_text(s, f"{self.w.secret.capitalize()}s: {len(self.groves_found)} of {len(self.w.groves)}"
                  f"     Challenge relics: {sum(self.challenge_found)} of {len(self.challenge_found)}",
                  30, INK, (W // 2, 634), "center")
        draw_text(s, "Press ENTER to play again", 28, (110, 60, 20), (W // 2, 676), "center")
        self.buttons.append((s.get_rect(), "again"))


if __name__ == "__main__":
    Game().run()
