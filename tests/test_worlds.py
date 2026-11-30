"""Checks every added world has to pass: its generated maps are playable, all its
art draws, and nothing in it carries a team, school or specific-sport brand."""
import os
import re
from collections import deque
from pathlib import Path

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

pygame.init()
pygame.display.set_mode((64, 64))

import art
import sound
from worlds import WORLDS

NEW_WORLDS = ["lunar", "camp", "city"]
SEEDS = range(8)
ROOT = Path(__file__).resolve().parent.parent

# Teams, leagues, schools and sports that must not show up in the art, names or text.
BRAND_WORDS = (
    "braves|hawks|falcons|atlanta united|dream|bulldogs?|yellow ?jackets?|panthers|eagles|emory|uga|"
    "georgia tech|georgia state|nfl|nba|mlb|mls|wnba|ncaa|olympics?|olympic|nike|adidas|gatorade|"
    "football|baseball|basketball|soccer|hockey|tennis|golf|volleyball|softball|lacrosse|rugby|"
    "swimming|gymnastics|wrestling|boxing|"
    # real transit agencies, stations, airlines, ride apps and vehicle makers
    "marta|hartsfield|peachtree|five points|amtrak|greyhound|megabus|uber|lyft|delta|southwest|jetblue|"
    "american airlines|united airlines|boeing|airbus|cessna|mta|bart|septa|wmata|cta|tube|"
    "grand central|penn station|union station|jfk|lax|o'?hare"
)
BRAND = re.compile(rf"\b({BRAND_WORDS})\b", re.IGNORECASE)


def world(key):
    return next(w for w in WORLDS if w.key == key)


def reachable(w):
    start = (w.start[1], w.start[0])
    seen, todo = {start}, deque([start])
    while todo:
        r, c = todo.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (r + dr, c + dc)
            if (0 <= n[0] < w.rows and 0 <= n[1] < w.cols and n not in seen
                    and w.map[n[0]][n[1]] not in w.solid):
                seen.add(n)
                todo.append(n)
    return seen


@pytest.mark.parametrize("key", NEW_WORLDS)
def test_world_is_registered_with_a_full_set_of_relics(key):
    w = world(key)
    assert (len(w.relics), len(w.challenge_relics)) == (14, 2)
    assert {k for k, _, _ in w.relics} | {k for k, _ in w.challenge_relics} <= set(w.relic_rows)
    assert {t for _, _, t in w.relics} <= set(art.TOPIC_COLOR)
    assert len({t for _, _, t in w.relics}) == 7


@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize("key", NEW_WORLDS)
def test_every_dig_site_and_chest_can_be_reached(key, seed):
    w = world(key)
    w.generate(seed)
    seen = reachable(w)
    assert set(w.site_relic) | set(w.challenge_sites) | set(w.chests) <= seen
    assert len(w.site_relic) == 14 and len(w.challenge_sites) == 2
    goal = next((r, c) for r, row in enumerate(w.map) for c, ch in enumerate(row) if ch == "G")
    assert any((goal[0] + dr, goal[1] + dc) in seen for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))


@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize("key", NEW_WORLDS)
def test_secret_groves_hide_ground_you_can_walk_on(key, seed):
    w = world(key)
    w.generate(seed)
    assert len(w.groves) == 8
    assert all(any(g == gid for g in w.grove_at.values()) for gid in w.groves)


@pytest.mark.parametrize("key", NEW_WORLDS)
def test_every_tile_on_the_map_can_be_drawn(key):
    w = world(key)
    w.generate(3)
    T = (art.TILE, art.TILE)
    drawn = set()
    for r, row in enumerate(w.map):
        for c, ch in enumerate(row):
            if ch not in drawn and ch not in "D!":
                assert w.art.map_tile(ch, r, c, w.map, r * 37 + c * 11).get_size() == T, ch
                drawn.add(ch)
    for topic in {t for _, _, t in w.relics} | {"remainders"}:
        assert w.art.dig_tile(1, topic, w.art.ground_for(5, 5, w.map)).get_size() == T
        assert w.art.dug_tile(1, topic).get_size() == T
    for f in range(5):
        assert w.art.water_tile(f).get_size() == T
        assert w.art.bridge_tile(f).get_size() == T
    for opened in (False, True):
        assert w.art.gate_tile(opened, 0.3).get_size() == T
        assert w.art.chest_tile(opened, 4).get_size() == T


@pytest.mark.parametrize("key", NEW_WORLDS)
def test_canopy_covers_a_grove(key):
    w = world(key)
    w.generate(2)
    gid = w.groves[0]
    cells = [(r, c) for r, row in enumerate(w.canopy) for c, ch in enumerate(row) if ch == gid]
    surf, (x, y) = w.art.canopy(cells, ord(gid))
    assert surf.get_width() > art.TILE and isinstance(x, int) and isinstance(y, int)


@pytest.mark.parametrize("key", NEW_WORLDS)
def test_every_sprite_is_a_clean_grid_of_palette_letters(key):
    w = world(key)
    sprites = {**w.relic_rows, "guide": w.guide_rows, "grove": w.grove_icon}
    for name, rows in sprites.items():
        assert len({len(row) for row in rows}) == 1, name
        assert set("".join(rows)) <= set(art.PAL) | {"."}, name
        assert art.sprite(rows).get_width() == len(rows[0]) + 2


@pytest.mark.parametrize("key", NEW_WORLDS)
def test_world_sounds_and_weather_exist(key):
    import sky
    w = world(key)
    assert set(w.animals) <= set(sound.ANIMALS)
    assert set(w.weather) <= set(sky.WEATHER)


@pytest.mark.parametrize("key", NEW_WORLDS)
def test_a_saved_game_comes_back_with_the_same_map(key, tmp_path, monkeypatch):
    import game
    import profiles
    real_store = profiles.Store
    monkeypatch.setattr(profiles, "Store", lambda: real_store(tmp_path))
    g = game.Game()
    g.store.create("Tester")
    g.profiles = g.store.load()
    g.choose(g.profiles[0])
    keys = [w.key for w in WORLDS]
    g.set_world(keys.index(key))
    g.start_game(1)
    g.found[0] = True
    g.stars = 1          # progress, so autosave writes the game
    first_map = list(g.w.map)
    g.autosave()
    g.set_world(0)
    g.set_world(keys.index(key))
    assert g.load_game()
    assert g.w.map == first_map and g.found[0]


@pytest.mark.parametrize("key", NEW_WORLDS)
def test_no_team_school_or_specific_sport_branding(key):
    w = world(key)
    words = [w.name, w.title, w.tagline, w.guide, w.goal, w.goal_hint, w.secret, w.secret_cover,
             w.secret_found, w.chest_found, w.animal_label,
             *(name for _, name, _ in w.relics), *(name for _, name in w.challenge_relics)]
    for text in words:
        assert not BRAND.search(text), text
    source = (ROOT / f"{key}.py").read_text()
    assert not BRAND.findall(source), BRAND.findall(source)


@pytest.mark.parametrize("key", NEW_WORLDS)
def test_canopy_has_no_gaps_over_a_grove(key):
    """Every tile of a grove must be fully covered, or the ground peeks through."""
    w = world(key)
    for seed in (2, 5):
        w.generate(seed)
        for gid in w.groves:
            cells = [(r, c) for r, row in enumerate(w.canopy) for c, ch in enumerate(row) if ch == gid]
            surf, (x0, y0) = w.art.canopy(cells, ord(gid))
            for r, c in cells:
                for px, py in ((0, 0), (15, 0), (0, 15), (15, 15)):
                    assert surf.get_at((c * art.TILE + px - x0, r * art.TILE + py - y0)).a == 255, (gid, r, c, px, py)
