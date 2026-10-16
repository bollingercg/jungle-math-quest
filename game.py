"""Jungle Relic Quest - a pixel-art math adventure for 4th graders.

Explore the jungle as an archaeologist, dig at the X marks, and answer math
questions (division, perimeter, area, radius & diameter, inches/feet/yards,
times-as-many & equations) to unearth 12 ancient relics. Find them all to open the Lost Temple!
"""
import math
import random
import sys

import pygame

import art
import diagrams
import sound
from art import C, PAL, RELICS, TILE, TOPIC_COLOR
from questions import TOPIC_INFO, make_questions

W, H = 1280, 720
LW, LH = 320, 180
SCALE = 4
MAP_Y = 20                 # low-res y where the map starts (HUD above)
QUESTIONS_PER_SITE = 3
FINAL_QUESTIONS = 5

MAP = [
    "TTTTTTTTTTTTTTTTTTTT",
    "T,.D..TTD.,.DT#####T",
    "T.....TT..D...##G##T",
    "T..::::::::::::::..T",
    "TT.:.,~~~~=~~~.:.D.T",
    "T.D:..~~~~=~~~.:...T",
    "T..:..D...:..D.:.DTT",
    "T.,::::::::::::::..T",
    "T.S.D.TT.D..,.TT.D.T",
    "TTTTTTTTTTTTTTTTTTTT",
]
# dig site (row, col) -> relic index in art.RELICS
SITE_RELIC = {
    (8, 9): 0, (5, 2): 1, (1, 3): 2, (8, 17): 3, (6, 6): 4,
    (6, 13): 5, (2, 10): 6, (4, 17): 7, (1, 12): 8, (6, 17): 9,
    (8, 4): 10, (1, 8): 11,
}
SOLID = set("T~#G")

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


# --------------------------------------------------------------- challenge
class Challenge:
    def __init__(self, topic, level, n, site=None):
        self.topic, self.site = topic, site
        self.questions = make_questions(topic, level, n)
        self.i = 0
        self.first_try = 0
        self.new_question()

    def new_question(self):
        self.input = ""
        self.tries = 0
        self.state = "ask"           # ask -> right | reveal
        self.show_hint = False
        self.shake = 0
        self.praise = random.choice(PRAISE)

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
        self.low = pygame.Surface((LW, LH))
        self.clock = pygame.time.Clock()
        sound.init()

        self.player_frames = [art.sprite(f) for f in art.PLAYER_FRAMES]
        self.toucan = art.sprite(art.TOUCAN)
        self.star = art.sprite(STAR_ROWS)
        self.relic_imgs = [art.sprite(art.RELIC_ROWS[k]) for k, _, _ in RELICS]
        self.water = [art.water_tile(f) for f in range(5)]
        self.bridge = [art.bridge_tile(f) for f in range(5)]
        self.shading = art.map_shading(MAP)
        self.vignette = art.vignette(LW, len(MAP) * TILE)
        self.clouds = [art.cloud_shadow(s) for s in (1, 2, 3)]
        self.player_shadow = art.blob_shadow(12, 4)
        self.backdrop = pygame.Surface((LW, LH))
        art.jungle_backdrop(self.backdrop, 0)
        self.particles = Particles()
        self.t = 0.0
        self.level = 1
        self.scene = "title"
        self.buttons = []
        self.reset()

    # ---------------------------------------------------------- state
    def reset(self):
        self.found = [False] * len(RELICS)
        self.site_stars = {}
        self.stars = 0
        self.answered = 0
        self.right_first = 0
        for r, row in enumerate(MAP):
            if "S" in row:
                self.px, self.py = row.index("S"), r
        self.pos = [self.px * TILE, self.py * TILE]
        self.moving = None             # (from, to, progress)
        self.facing = 1
        self.walk = 0
        self.bubble = ("Hi! I'm Professor Tuki! Walk to the X marks with the ARROW KEYS "
                       f"and dig up all {len(RELICS)} lost relics. Then the Lost Temple will open!")
        self.bubble_time = 7.0
        self.challenge = None
        self.relic_shown = None
        self.butterflies = [[random.uniform(20, 300), random.uniform(30, 170), random.uniform(0, 6),
                             random.choice([PAL["M"], PAL["Y"], PAL["C"], PAL["O"]])] for _ in range(7)]
        self.build_map()

    @property
    def gate_open(self):
        return all(self.found)

    def site_done(self, pos):
        return self.found[SITE_RELIC[pos]]

    def build_map(self):
        s = pygame.Surface((LW, 10 * TILE))
        for r, row in enumerate(MAP):
            for c, ch in enumerate(row):
                seed = r * 37 + c * 11
                if ch == "T":
                    tile = art.tree_tile(seed)
                elif ch == ",":
                    tile = art.flower_tile(seed)
                elif ch == ":":
                    tile = art.path_tile(seed)
                elif ch == "#":
                    tile = art.ruin_tile(seed)
                elif ch == "D":
                    topic = RELICS[SITE_RELIC[(r, c)]][2]
                    tile = (art.dug_tile if self.site_done((r, c)) else art.dig_tile)(seed, topic)
                else:
                    tile = art.grass_tile(seed)
                s.blit(tile, (c * TILE, r * TILE))
        self.map_surf = s

    # ------------------------------------------------------------ loop
    def run(self):
        while True:
            dt = self.clock.tick(60) / 1000
            self.t += dt
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if e.type == pygame.KEYDOWN and e.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                    continue
                getattr(self, f"event_{self.scene}")(e)
            getattr(self, f"update_{self.scene}", lambda dt: None)(dt)
            self.particles.update()
            self.draw()
            pygame.display.flip()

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
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_q):
            action = "quit"
        if action == "quit":
            pygame.quit()
            sys.exit()
        if action in (1, 2):
            sound.play("dig")
            self.level = action
            self.reset()
            self.scene = "map"

    def draw_title(self):
        self.low.blit(self.backdrop, (0, 0))
        bob = int(math.sin(self.t * 3) * 2)
        p = pygame.transform.scale_by(self.player_frames[int(self.t * 3) % 2], 3)
        self.low.blit(p, (40, 96 + bob))
        tk = pygame.transform.flip(pygame.transform.scale_by(self.toucan, 3), True, False)
        self.low.blit(tk, (232, 100 - bob))
        for i, img in enumerate(self.relic_imgs):
            a = self.t * 0.8 + i * 2 * math.pi / len(self.relic_imgs)
            self.low.blit(img, (152 + math.cos(a) * 150 - 6, 90 + math.sin(a) * 84 - 6))
        self.blit_low()

        title = "JUNGLE RELIC QUEST"
        draw_text(self.screen, title, 52, INK, (W // 2 + 8, 78), "center", px=2)
        draw_text(self.screen, title, 52, (255, 90, 40), (W // 2 + 4, 74), "center", px=2)
        draw_text(self.screen, title, 52, GOLD, (W // 2, 70), "center", px=2)
        chunky_box(self.screen, (300, 140, 680, 64), (255, 240, 195), light=WHITE)
        draw_text(self.screen, "A math adventure for brave archaeologists!", 36, INK, (W // 2, 172), "center")

        chunky_box(self.screen, (372, 228, 536, 382), (40, 30, 80), b=4)
        draw_text(self.screen, "Choose your rank:", 38, WHITE, (W // 2, 258), "center")
        self.button((412, 286, 456, 76), "1  -  EXPLORER  (easier)", (40, 235, 140), 1, 36)
        self.button((412, 378, 456, 76), "2  -  EXPERT  (harder)", (255, 150, 30), 2, 36)
        draw_text(self.screen, "Move: ARROW KEYS   Answer: type numbers + ENTER", 26, (200, 220, 255),
                  (W // 2, 580), "center")
        self.button((462, 470, 356, 64), "QUIT  (Esc)", (200, 190, 220), "quit", 34)
        draw_text(self.screen, "Division  *  Perimeter  *  Area  *  Radius  *  Inches, Feet & Yards  *  Equations",
                  28, WHITE, (W // 2, 650), "center", shadow=INK)

    # ------------------------------------------------------------- map
    def event_map(self, e):
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
            self.scene = "title"

    def update_map(self, dt):
        self.bubble_time -= dt
        for b in self.butterflies:
            b[2] += dt
            b[0] += math.cos(b[2] * 0.7) * 0.4
            b[1] += math.sin(b[2] * 1.3) * 0.3
            b[0] %= LW
            b[1] = min(max(b[1], MAP_Y + 4), LH - 4)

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
        dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
        if dx:
            dy = 0
        if not (dx or dy):
            return
        if dx:
            self.facing = dx
        tx, ty = self.px + dx, self.py + dy
        ch = MAP[ty][tx]
        if ch == "G" and self.gate_open:
            self.moving = ((self.px, self.py), (tx, ty), 0.0)
        elif ch == "G":
            if self.bubble_time < 0.5:
                sound.play("bump")
                found = sum(self.found)
                self.say(f"The temple door is sealed tight! You have {found} of {len(RELICS)} relics. "
                         f"Find them all to open it!", 4)
        elif ch not in SOLID:
            self.moving = ((self.px, self.py), (tx, ty), 0.0)
            self.walk += 1

    def say(self, text, secs=4.0):
        self.bubble, self.bubble_time = text, secs

    def arrive(self):
        here = (self.py, self.px)
        ch = MAP[self.py][self.px]
        if ch == "D" and not self.site_done(here):
            topic = RELICS[SITE_RELIC[here]][2]
            sound.play("dig")
            self.challenge = Challenge(topic, self.level, QUESTIONS_PER_SITE, site=here)
            self.scene = "challenge"
        elif ch == "G":
            sound.play("dig")
            self.challenge = Challenge(None, self.level, FINAL_QUESTIONS)
            self.scene = "challenge"

    def draw_map(self):
        low = self.low
        low.fill(INK)
        low.blit(self.map_surf, (0, MAP_Y))
        f = int(self.t * 4) % 5
        for r, row in enumerate(MAP):
            for c, ch in enumerate(row):
                x, y = c * TILE, MAP_Y + r * TILE
                if ch == "~":
                    low.blit(self.water[(f + c) % 5], (x, y))
                elif ch == "=":
                    low.blit(self.bridge[f], (x, y))
                elif ch == "G":
                    low.blit(art.gate_tile(self.gate_open, self.t), (x, y))
        for layer in self.shading:
            low.blit(layer, (0, MAP_Y))
        for r, row in enumerate(MAP):
            for c, ch in enumerate(row):
                x, y = c * TILE, MAP_Y + r * TILE
                if ch == "G" and self.gate_open:
                    pulse = 0.8 + 0.2 * math.sin(self.t * 6)
                    art.glow(low, (x + 8, y + 9), 22, GOLD, pulse)
                    art.sparkle(low, x + 2, y + 2, self.t * 5, GOLD)
                    art.sparkle(low, x + 13, y + 6, self.t * 5 + 2, GOLD)
                elif ch == "D" and not self.site_done((r, c)):
                    topic = RELICS[SITE_RELIC[(r, c)]][2]
                    pulse = 0.55 + 0.45 * math.sin(self.t * 3 + c)
                    art.glow(low, (x + 8, y + 9), 10, TOPIC_COLOR[topic], pulse)
                    art.sparkle(low, x + 13, y + 3, self.t * 4 + c, WHITE)
        for bx, by, ph, col in self.butterflies:
            wing = int(ph * 8) % 2
            low.set_at((int(bx), int(by)), INK)
            low.set_at((int(bx) - 1, int(by) - wing), col)
            low.set_at((int(bx) + 1, int(by) - wing), col)

        moving = self.moving is not None
        frame = self.player_frames[(int(self.t * 8) % 2) if moving else 0]
        if self.facing < 0:
            frame = pygame.transform.flip(frame, True, False)
        x, y = int(self.pos[0]), int(self.pos[1]) + MAP_Y
        low.blit(self.player_shadow, (x + 3, y + 13))
        low.blit(frame, (x + 1, y - 3))
        map_h = len(MAP) * TILE
        low.set_clip((0, MAP_Y, LW, map_h))
        for k, cloud in enumerate(self.clouds):  # cloud shadows drift across the jungle
            cw, ch_ = cloud.get_size()
            span = LW + cw
            cx = (self.t * (6 + 3 * k) + k * span / 3) % span - cw
            cy = MAP_Y + (k * 53 + 10) % (map_h - ch_ // 2) - ch_ // 3
            low.blit(cloud, (int(cx), int(cy)))
        low.set_clip(None)
        low.blit(self.vignette, (0, MAP_Y))
        self.blit_low()
        self.draw_hud()
        if self.bubble_time > 0:
            self.draw_map_bubble(self.bubble)

    def draw_hud(self):
        s = self.screen
        pygame.draw.rect(s, (40, 30, 80), (0, 0, W, MAP_Y * SCALE))
        pygame.draw.rect(s, GOLD, (0, MAP_Y * SCALE - 4, W, 4))
        draw_text(s, "RELICS", 30, GOLD, (14, 28))
        for i, img in enumerate(self.relic_imgs):
            big = pygame.transform.scale_by(img, 3)
            x = 108 + i * 48
            chunky_box(s, (x - 2, 10, 46, 58), (70, 55, 120) if self.found[i] else (25, 20, 45),
                       border=TOPIC_COLOR[RELICS[i][2]])
            if self.found[i]:
                s.blit(big, big.get_rect(center=(x + 21, 39)))
            else:
                draw_text(s, "?", 32, (90, 80, 140), (x + 21, 39), "center")
        legend = [("Division", "division"), ("Perimeter", "perimeter"), ("Area", "area"),
                  ("Radius", "radius"), ("in / ft / yd", "units"), ("Equations", "equations")]
        for k, (name, topic) in enumerate(legend):
            x, y = 696 + (k % 3) * 116, 14 + (k // 3) * 30
            pygame.draw.rect(s, TOPIC_COLOR[topic], (x, y + 4, 14, 14))
            draw_text(s, name, 24, WHITE, (x + 20, y + 1))
        s.blit(pygame.transform.scale_by(self.star, 3), (W - 220, 18))
        draw_text(s, f"x {self.stars}", 40, WHITE, (W - 175, 24), px=1)
        draw_text(s, "EXPERT" if self.level == 2 else "EXPLORER", 24, (200, 220, 255), (W - 20, 6), "topright")
        draw_text(s, "Esc: menu", 20, (150, 140, 200), (W - 20, 58), "topright")

    def draw_map_bubble(self, text):
        s = self.screen
        top = self.py >= 5
        box = pygame.Rect(140, 100 if top else H - 140, W - 280, 120)
        chunky_box(s, box, (255, 240, 195), light=WHITE)
        tk = pygame.transform.scale_by(self.toucan, 5)
        s.blit(tk, (box.x - 70, box.y + 20))
        draw_wrapped(s, text, 32, INK, box.x + 24, box.y + 18, box.w - 48)

    # ------------------------------------------------------- challenge
    def submit(self):
        ch = self.challenge
        if ch.state != "ask":
            self.next_question()
            return
        if not ch.input:
            return
        if int(ch.input) == ch.q.answer:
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
            if ch.tries == 1:
                ch.show_hint = True
                ch.input = ""
            else:
                ch.state = "reveal"
                self.answered += 1

    def next_question(self):
        ch = self.challenge
        ch.i += 1
        if not ch.done:
            ch.new_question()
            return
        self.stars += ch.first_try
        if ch.site is not None:
            idx = SITE_RELIC[ch.site]
            self.found[idx] = True
            self.site_stars[ch.site] = ch.first_try
            self.relic_shown = idx
            self.build_map()
            self.scene = "relic"
            sound.play("relic")
            self.particles.burst(160, 80, 120, speed=3.5)
        else:
            self.scene = "victory"
            sound.play("gate")
            self.particles.burst(160, 70, 200, speed=4)

    def event_challenge(self, e):
        ch = self.challenge
        action = self.clicked_button(e)
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                action = "leave"
            elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                action = "go"
            elif e.key == pygame.K_BACKSPACE:
                action = "del"
            elif e.key == pygame.K_h:
                action = "hint"
            elif e.unicode.isdigit():
                action = e.unicode
        if action is None:
            return
        if action == "leave":
            self.scene = "map"
            self.say("No worries! Come back to this dig site whenever you're ready.", 3)
        elif action == "go":
            self.submit()
        elif action == "hint" and ch.state == "ask":
            ch.show_hint = True
            sound.play("click")
        elif ch.state == "ask" and action == "del":
            ch.input = ch.input[:-1]
            sound.play("click")
        elif ch.state == "ask" and len(action) == 1 and action.isdigit() and len(ch.input) < 5:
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
            return f"Good try! The answer is {q.answer} {q.unit}.  {q.explain}"
        if ch.tries == 1:
            return f"Not quite - try again! HINT: {q.hint}"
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
        low.blit(pygame.transform.scale_by(self.toucan, 2), (2, 138 + bob))
        labels = diagrams.draw(low, q.diagram, reveal, self.t)
        self.blit_low()

        s = self.screen
        title = TOPIC_INFO[q.topic][0].upper() if ch.topic else "LOST TEMPLE FINAL CHALLENGE"
        draw_text(s, ("DIG SITE: " if ch.topic else "") + title, 30, INK, (24, 34), "midleft", px=2)
        draw_text(s, f"Question {ch.i + 1} of {len(ch.questions)}", 36, INK, (W - 24, 34), "midright")
        for lab in labels:
            draw_text(s, lab["text"], lab["size"], lab["color"], lab["pos"], lab["anchor"])

        # Professor Tuki's speech bubble
        draw_text(s, "Professor Tuki says:", 24, (120, 60, 20), (182, 500))
        draw_wrapped(s, self.bubble_text(), 28, INK, 182, 528, 434, gap=3)

        # question
        draw_wrapped(s, q.prompt, 40, INK, 668, 108, 580, gap=8)

        # answer box
        sx = int(math.sin(ch.shake * 60) * 10) if ch.shake else 0
        box = pygame.Rect(668 + sx, 316, 320, 76)
        fill = {"right": (150, 255, 160), "reveal": (255, 220, 150)}.get(ch.state, WHITE)
        chunky_box(s, box, fill)
        shown = str(q.answer) if ch.state == "reveal" else ch.input
        cursor = "_" if ch.state == "ask" and int(self.t * 2) % 2 == 0 else ""
        draw_text(s, shown + cursor, 40, INK, (box.x + 18, box.centery), "midleft", px=2)
        draw_text(s, q.unit, 40, INK, (box.right + 14, box.centery), "midleft")
        if ch.state == "right":
            draw_text(s, "CORRECT!", 34, (0, 150, 60), (box.right + 14, box.y - 4), "bottomleft", px=1)

        # keypad
        asking = ch.state == "ask"
        keys = ["7", "8", "9", "4", "5", "6", "1", "2", "3", "del", "0", "go"]
        for k, key in enumerate(keys):
            r, c = divmod(k, 3)
            rect = (668 + c * 112, 412 + r * 66, 104, 58)
            if key == "go":
                label = "NEXT" if not asking else "GO!"
                self.button(rect, label, (40, 235, 140), "go", 34)
            elif key == "del":
                self.button(rect, "DEL", (255, 120, 120), "del", 30, asking)
            else:
                self.button(rect, key, (255, 238, 150), key, 44, asking)

        # side column: hint, stars, leave
        self.button((1020, 412, 220, 58), "HINT (H)", (120, 210, 255), "hint", 32,
                    asking and not ch.show_hint)
        draw_text(s, "Stars here:", 26, INK, (1024, 492))
        for k in range(ch.first_try):
            s.blit(pygame.transform.scale_by(self.star, 3), (1024 + k * 40, 522))
        if not asking:
            draw_text(s, "Press ENTER", 28, INK, (1024, 580))
        self.button((1020, 610, 220, 50), "Leave (Esc)", (200, 190, 220), "leave", 26)

    # ----------------------------------------------------------- relic
    def event_relic(self, e):
        go = (e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)) \
            or self.clicked_button(e)
        if go:
            self.scene = "map"
            if self.gate_open:
                sound.play("gate")
                self.say(f"WOW! You found all {len(RELICS)} relics! The Lost Temple door is OPEN! "
                         "Walk to the golden door in the ruins!", 8)
            else:
                left = len(RELICS) - sum(self.found)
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
        idx = self.relic_shown
        _, name, topic = RELICS[idx]
        self.draw_rays(160, 80, [TOPIC_COLOR[topic], (255, 245, 180)])
        img = pygame.transform.scale_by(self.relic_imgs[idx], 6)
        bob = int(math.sin(self.t * 3) * 3)
        self.low.blit(img, img.get_rect(center=(160, 80 + bob)))
        art.sparkle(self.low, 120, 50, self.t * 5, WHITE)
        art.sparkle(self.low, 205, 110, self.t * 5 + 2, WHITE)
        self.blit_low()
        s = self.screen
        chunky_box(s, (240, 520, 800, 180), (255, 240, 195), light=WHITE)
        draw_text(s, "YOU FOUND A RELIC!", 40, (255, 90, 40), (W // 2, 40), "midtop", px=2, shadow=INK)
        draw_text(s, f"The {name}!", 48, INK, (W // 2, 560), "center")
        got = self.site_stars.get(next(p for p, i in SITE_RELIC.items() if i == idx), 0)
        draw_text(s, f"Stars earned: {got} of {QUESTIONS_PER_SITE}", 32, INK, (W // 2, 606), "center")
        draw_text(s, f"Relics: {sum(self.found)} / {len(RELICS)}      Press ENTER to keep exploring",
                  28, (110, 60, 20), (W // 2, 650), "center")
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
        for i, img in enumerate(self.relic_imgs):
            big = pygame.transform.scale_by(img, 2)
            x = 8 + i * 25
            self.low.blit(big, big.get_rect(center=(x + 12, 112 + int(math.sin(self.t * 3 + i) * 3))))
        p = pygame.transform.scale_by(self.player_frames[0], 3)
        self.low.blit(p, (60, 20))
        tk = pygame.transform.flip(pygame.transform.scale_by(self.toucan, 3), True, False)
        self.low.blit(tk, (210, 26))
        self.blit_low()
        s = self.screen
        draw_text(s, "MASTER ARCHAEOLOGIST!", 48, GOLD, (W // 2, 70), "center", px=2, shadow=INK)
        chunky_box(s, (240, 540, 800, 160), (255, 240, 195), light=WHITE)
        draw_text(s, f"You opened the Lost Temple and found all {len(RELICS)} relics!", 34, INK, (W // 2, 580), "center")
        draw_text(s, f"Stars: {self.stars}     Right on the first try: {self.right_first} of {self.answered}",
                  32, INK, (W // 2, 622), "center")
        draw_text(s, "Press ENTER to play again", 28, (110, 60, 20), (W // 2, 662), "center")
        self.buttons.append((s.get_rect(), "again"))


if __name__ == "__main__":
    Game().run()
