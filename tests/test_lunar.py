import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

pygame.init()
pygame.display.set_mode((64, 64))

import sky
from worlds import WORLDS


def lunar():
    return next(w for w in WORLDS if w.key == "lunar")


def test_lunar_weather_has_dust_storms_and_meteor_showers():
    w = lunar()
    assert {"dust", "meteors"} <= set(w.weather) <= set(sky.WEATHER)
    assert "rain" not in w.weather and "cloudy" not in w.weather
    s = sky.Sky((0, 0, 320, 180), w.weather)
    for kind in ("dust", "meteors"):
        s.set_weather(kind)
        for _ in range(240):
            s.update(1 / 30, (0, 0))
        low = pygame.Surface((320, 180))
        s.draw_ground(low, 0)
        s.draw_air(low)
        assert s.levels[kind] > 0.9
