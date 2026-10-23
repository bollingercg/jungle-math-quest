"""Weather and the day / night cycle. Purely for looks: nothing here changes how
the explorer moves or what they can do.

The sky keeps a few "levels" (clouds, overcast, rain, snow, fog, storm, and
the Lunar Base's dust and meteors) that
ease toward the current weather's targets, so a sunny day clouds over, then
the rain sets in, rather than flipping all at once.
"""
import math
import random

import pygame

import sound

DAY_LENGTH = 360.0          # seconds for one full day + night
EASE = 0.15                 # how fast weather levels drift toward their targets (per second)

# (fraction of the day, light color multiplied over the map)
DAYLIGHT = [
    (0.00, (255, 180, 160)),   # dawn
    (0.07, (255, 255, 255)),
    (0.50, (255, 250, 235)),
    (0.58, (255, 165, 115)),   # sunset
    (0.65, (105, 115, 185)),   # night
    (0.93, (105, 115, 185)),
    (1.00, (255, 180, 160)),
]
PHASES = [(0.00, "Dawn"), (0.05, "Day"), (0.55, "Dusk"), (0.64, "Night"), (0.94, "Dawn")]
NIGHT_LUM = sum(DAYLIGHT[4][1]) / 3

WEATHER = {
    "clear":    dict(label="Clear"),
    "cloudy":   dict(label="Cloudy", clouds=1),
    "overcast": dict(label="Overcast", clouds=1, overcast=1),
    "rain":     dict(label="Rainy", clouds=1, overcast=0.8, rain=1),
    "storm":    dict(label="Thunderstorm", clouds=1, overcast=1, rain=1.6, storm=1),
    "fog":      dict(label="Foggy", overcast=0.4, fog=1),
    "snow":     dict(label="Snowy", clouds=0.6, overcast=0.6, snow=1),
    "dust":     dict(label="Dust storm", overcast=0.5, dust=1),
    "meteors":  dict(label="Meteor shower", meteors=1),
}
LEVELS = ("clouds", "overcast", "rain", "snow", "fog", "storm", "dust", "meteors")


def _lerp(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


def _fog_layer(w, h, seed=7, color=(235, 238, 245)):
    """Soft drifting fog banks, twice the view wide so they can scroll and wrap."""
    rnd = random.Random(seed)
    s = pygame.Surface((w * 2, h), pygame.SRCALPHA)
    for _ in range(40):
        rw, rh = rnd.randrange(50, 120), rnd.randrange(14, 30)
        x, y = rnd.randrange(0, w * 2 - rw), rnd.randrange(-6, h - rh + 6)
        for k in range(3):  # stepped edges, thicker in the middle
            pygame.draw.ellipse(s, (*color, 60), (x + k * 6, y + k * 3, rw - k * 12, rh - k * 6))
    return s


class Sky:
    def __init__(self, view, pool, fireflies=True):
        self.view = pygame.Rect(view)       # low-res rect the map is drawn in
        self.pool = pool
        self.fireflies = fireflies
        self.fog = _fog_layer(self.view.w, self.view.h)
        self.haze = _fog_layer(self.view.w, self.view.h, seed=11, color=(176, 164, 150))
        self.reset()

    def reset(self):
        self.time = 0.12                    # start on a fresh morning...
        self.weather = "clear"              # ...with clear skies
        self.levels = dict.fromkeys(LEVELS, 0.0)
        self.next_change = random.uniform(45, 90)
        self.drops, self.splashes, self.flakes, self.flies = [], [], [], []
        self.motes, self.streaks = [], []
        self.flash = 0.0
        self.thunder_in = None
        self.cam = None

    # ------------------------------------------------------------ state
    @property
    def phase(self):
        return [name for start, name in PHASES if self.time >= start][-1]

    @property
    def label(self):
        return f"{self.phase}  -  {WEATHER[self.weather]['label']}"

    def daylight(self):
        for (t0, c0), (t1, c1) in zip(DAYLIGHT, DAYLIGHT[1:]):
            if t0 <= self.time <= t1:
                return _lerp(c0, c1, (self.time - t0) / (t1 - t0))
        return DAYLIGHT[0][1]

    def tint(self):
        """The color multiplied over the whole map: daylight, grayed by clouds."""
        light = self.daylight()
        g = sum(light) / 3
        return _lerp(light, (g * 0.72, g * 0.74, g * 0.8), self.levels["overcast"] * 0.8)

    @property
    def darkness(self):
        """0 in full daylight, 1 in the dead of night (lights glow brighter)."""
        lum = sum(self.daylight()) / 3
        return min(1.0, max(0.0, (255 - lum) / (255 - NIGHT_LUM)))

    def next_weather(self):
        """Skip to the next kind of weather this world gets (the W key)."""
        kinds = list(dict.fromkeys(self.pool))
        self.set_weather(kinds[(kinds.index(self.weather) + 1) % len(kinds)])

    def skip_time(self):
        """Jump ahead to the next part of the day (the T key)."""
        starts = [start for start, _ in PHASES[1:]]   # dawn wraps past midnight, so skip its 0.0 start
        self.time = next((s for s in starts if s > self.time + 0.001), starts[0])

    def set_weather(self, kind):
        self.weather = kind
        self.next_change = random.uniform(60, 120)

    # ----------------------------------------------------------- update
    def update(self, dt, cam):
        self.time = (self.time + dt / DAY_LENGTH) % 1.0
        self.next_change -= dt
        if self.next_change <= 0:
            self.set_weather(random.choice([k for k in self.pool if k != self.weather]))
        target = WEATHER[self.weather]
        for k in LEVELS:
            goal, cur = target.get(k, 0.0), self.levels[k]
            step = EASE * dt
            self.levels[k] = min(goal, cur + step) if cur < goal else max(goal, cur - step)

        # rain and snow live in screen space: when the camera moves, shift them with the world
        dx, dy = (0, 0) if self.cam is None else (self.cam[0] - cam[0], self.cam[1] - cam[1])
        self.cam = cam
        v = self.view
        rain, snow = self.levels["rain"], self.levels["snow"]

        want = int(rain * 90)
        while len(self.drops) < want:
            self.drops.append(self._drop(top=False))
        del self.drops[want:]
        speed = 4 + 1.5 * rain
        for d in self.drops:
            d[0] += dx - speed * 0.25
            d[1] += dy + speed
            if d[1] >= d[2]:
                self.splashes.append([d[0], d[2], 0.15])
                d[:] = self._drop()
            d[0] = (d[0] - v.x) % v.w + v.x
        for s in self.splashes:
            s[0] += dx
            s[1] += dy
            s[2] -= dt
        self.splashes = [s for s in self.splashes if s[2] > 0]

        want = int(snow * 140)
        while len(self.flakes) < want:
            self.flakes.append([random.uniform(v.left, v.right), random.uniform(v.top, v.bottom),
                                random.uniform(0, 6), random.uniform(0.25, 0.6), random.random() < 0.4])
        del self.flakes[want:]
        for f in self.flakes:
            f[2] += dt
            f[0] = (f[0] + dx + math.sin(f[2] * 1.3) * 0.3 + 0.1 - v.x) % v.w + v.x
            f[1] = (f[1] + dy + f[3] - v.y) % v.h + v.y

        # dust storms blow grains of moon dust sideways across the view
        want = int(self.levels["dust"] * 110)
        while len(self.motes) < want:
            self.motes.append([random.uniform(v.left, v.right), random.uniform(v.top, v.bottom),
                               random.uniform(0.8, 1.8), random.random() < 0.3])
        del self.motes[want:]
        for m in self.motes:
            m[0] = (m[0] + dx + m[2] * 1.6 - v.x) % v.w + v.x
            m[1] = (m[1] + dy + math.sin(m[0] * 0.2) * 0.15 - v.y) % v.h + v.y

        # meteor showers: bright streaks that burn across the sky and are gone
        if random.random() < self.levels["meteors"] * dt * 2.2:
            self.streaks.append([random.uniform(v.left, v.right + 80), v.top - 6, 0.0,
                                 random.uniform(2.6, 3.8), random.uniform(0.5, 0.9)])
        for st in self.streaks:
            st[0] += dx - st[3]
            st[1] += dy + st[3] * 0.55
            st[2] += dt
        self.streaks = [st for st in self.streaks if st[2] < st[4] and st[1] < v.bottom]

        # fireflies come out after dark when it isn't pouring
        want = int(self.darkness * 14 * (1 - min(1.0, rain + snow))) if self.fireflies else 0
        while len(self.flies) < want:
            self.flies.append([random.uniform(v.left, v.right), random.uniform(v.top, v.bottom),
                               random.uniform(0, 6)])
        del self.flies[want:]
        for f in self.flies:
            f[2] += dt
            f[0] = (f[0] + dx + math.cos(f[2] * 0.8) * 0.25 - v.x) % v.w + v.x
            f[1] = (f[1] + dy + math.sin(f[2] * 1.1) * 0.2 - v.y) % v.h + v.y

        # lightning, then the thunder a moment later
        self.flash = max(0.0, self.flash - dt * 3)
        if self.levels["storm"] > 0.6 and random.random() < dt / 7:
            self.flash = 1.0
            self.thunder_in = random.uniform(0.4, 1.5)
        if self.thunder_in is not None:
            self.thunder_in -= dt
            if self.thunder_in <= 0:
                sound.thunder(random.uniform(0.6, 1.0))
                self.thunder_in = None
        sound.rain(min(1.0, rain))

    def _drop(self, top=True):
        v = self.view
        y = v.top - random.uniform(0, 20) if top else random.uniform(v.top, v.bottom)
        return [random.uniform(v.left, v.right + 20), y, random.uniform(max(y, v.top) + 10, v.bottom + 4)]

    # ------------------------------------------------------------- draw
    def draw_ground(self, low, cam_x):
        """Fog and a dusting of snow: drawn before the light tint so night darkens them too."""
        v = self.view
        snow, fog, dust = self.levels["snow"], self.levels["fog"], self.levels["dust"]
        if dust > 0.01:
            low.fill((int(48 * dust), int(44 * dust), int(40 * dust)), v, special_flags=pygame.BLEND_RGB_ADD)
            hw = self.haze.get_width()
            x = -int(pygame.time.get_ticks() / 1000 * 14 + cam_x * 0.6) % hw
            self.haze.set_alpha(int(255 * dust))
            low.blit(self.haze, (v.x + x - hw, v.y))
            low.blit(self.haze, (v.x + x, v.y))
        if snow > 0.01:
            low.fill((int(55 * snow), int(55 * snow), int(62 * snow)), v, special_flags=pygame.BLEND_RGB_ADD)
        if fog > 0.01:
            low.fill((int(80 * fog),) * 3, v, special_flags=pygame.BLEND_RGB_ADD)
            fw = self.fog.get_width()
            x = -int(pygame.time.get_ticks() / 1000 * 5 + cam_x * 0.6) % fw
            self.fog.set_alpha(int(255 * fog))
            low.blit(self.fog, (v.x + x - fw, v.y))
            low.blit(self.fog, (v.x + x, v.y))

    def draw_light(self, low):
        low.fill(self.tint(), self.view, special_flags=pygame.BLEND_MULT)

    def draw_air(self, low):
        """Rain, snow, fireflies and lightning, on top of everything on the map."""
        tint = self.tint()

        def lit(color, keep=0.4):  # dim with the light, but never quite to black
            return _lerp([c * t / 255 for c, t in zip(color, tint)], color, keep)

        rain_c, splash_c = lit((175, 195, 235)), lit((215, 230, 255))
        for x, y, _ in self.drops:
            pygame.draw.line(low, rain_c, (int(x), int(y)), (int(x) - 1, int(y) + 3))
        for x, y, life in self.splashes:
            r = 1 if life > 0.08 else 2
            low.set_at((int(x) - r, int(y)), splash_c)
            low.set_at((int(x) + r, int(y)), splash_c)
        snow_c = lit((245, 248, 255), 0.6)
        for x, y, _, _, big in self.flakes:
            if big:
                pygame.draw.rect(low, snow_c, (int(x), int(y), 2, 2))
            else:
                low.set_at((int(x), int(y)), snow_c)
        dust_c = lit((214, 200, 184), 0.5)
        for x, y, _, big in self.motes:
            low.set_at((int(x), int(y)), dust_c)
            if big:
                low.set_at((int(x) + 1, int(y)), dust_c)
        for x, y, age, speed, life in self.streaks:
            fade = min(1.0, 3 * (1 - age / life))
            tail = [(x + k * 1.6, y - k * 0.9) for k in range(8)]   # a hot head and a tail that cools to orange
            for k, (p0, p1) in enumerate(zip(tail, tail[1:])):
                col = (255, 255 - 24 * k, max(0, 235 - 40 * k))
                pygame.draw.line(low, tuple(int(c * fade) for c in col), p0, p1)
        for x, y, ph in self.flies:
            if math.sin(ph * 3) > -0.2:
                low.set_at((int(x), int(y)), (220, 255, 120))
        if self.flash > 0:
            v = int(150 * self.flash)
            low.fill((v, v, v), self.view, special_flags=pygame.BLEND_RGB_ADD)
