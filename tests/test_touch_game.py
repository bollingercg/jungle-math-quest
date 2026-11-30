"""Touch controls in the running game: tap the map to walk there, map buttons, the letter keyboard."""
import os

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

import touch


@pytest.fixture
def g(tmp_path, monkeypatch):
    import game
    import profiles
    real_store = profiles.Store
    monkeypatch.setattr(profiles, "Store", lambda: real_store(tmp_path))
    g = game.Game()
    g.store.create("Tester")
    g.profiles = g.store.load()
    g.choose(g.profiles[0])
    g.set_world(0)
    g.start_game(1)
    return g


def tap(g, pos):
    g.draw()                                   # buttons are registered while drawing
    g.event_map(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos, touch=True))


def screen_pos(g, x, y):
    """Screen pixel at the middle of map tile (x, y)."""
    import game
    cx, cy = (int(v) for v in g.camera_target())
    return (int((x * game.TILE + game.TILE / 2 - cx) * game.SCALE),
            int((y * game.TILE + game.TILE / 2 - cy + game.MAP_Y) * game.SCALE))


def far_open_tile(g):
    """An open tile on screen a few steps from the explorer (not the door or a dig site)."""
    w = g.w
    for dist in range(4, 1, -1):
        for x, y in ((g.px + dist, g.py), (g.px - dist, g.py), (g.px, g.py + dist), (g.px, g.py - dist)):
            if 0 <= y < w.rows and 0 <= x < w.cols and w.map[y][x] not in w.solid and w.map[y][x] not in "GD!":
                pos = screen_pos(g, x, y)
                if pos[1] > 100 and 300 < pos[0] < 1100 and g.tile_at(pos) == (x, y):
                    g.walk_to((x, y))
                    if g.path:
                        g.path = []
                        return (x, y), pos
    pytest.skip("no open tile near the start on this map")


def walk(g, frames=400):
    for _ in range(frames):
        g.update_map(1 / 30)
        if not g.path and not g.moving:
            return


def test_tapping_the_map_walks_the_explorer_there(g):
    goal, pos = far_open_tile(g)
    tap(g, pos)
    assert g.path and g.path[-1] == goal
    walk(g)
    assert (g.px, g.py) == goal and g.scene == "map"


def test_a_planned_route_never_walks_through_an_unfinished_dig_site(g):
    w = g.w
    sites = [(c, r) for (r, c) in w.site_relic]
    goal = next(s for s in sites)
    g.walk_to(goal)
    assert g.path and g.path[-1] == goal
    assert not any(step in sites for step in g.path[:-1])


def test_tapping_a_wall_plans_nothing(g):
    w = g.w
    wall = next((x, y) for y in range(w.rows) for x in range(w.cols) if w.map[y][x] in w.solid - {"G"})
    g.walk_to(wall)
    assert g.path == []


def test_menu_button_leaves_the_map_and_dpad_press_does_not_plan_a_route(g):
    g.touch = True
    rect, _ = touch.dpad()[0]
    tap(g, rect.center)
    assert g.path == [] and g.scene == "map"
    menu = next(r for r, a in g.buttons if a == "menu")
    tap(g, menu.center)
    assert g.scene == "title"


def test_arrow_key_cancels_a_tapped_route(g):
    goal, pos = far_open_tile(g)
    tap(g, pos)
    g.event_map(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT, unicode="", mod=0))
    assert g.path == []


def press(g, action):
    g.draw()
    rect = next(r for r, a in g.buttons if a == action)
    g.event_form(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center, touch=True))


def test_a_new_explorer_can_be_named_with_the_on_screen_keyboard(g):
    g.touch = True
    g.open_form()
    assert g.form["keyboard"]
    for k in ("key", "s"), ("key", "a"), ("key", "m"), ("key", "m"), ("key", "del"):
        press(g, k)
    assert g.form["name"] == "Sam"
    press(g, ("key", "ok"))
    assert not g.form["keyboard"]
    press(g, "keyboard")                       # tap the name box to bring it back
    assert g.form["keyboard"]
    press(g, "done")
    assert g.profile["name"] == "Sam" and g.scene == "title"


def test_keyboard_stays_hidden_for_keyboard_players(g):
    g.open_form()
    assert not g.form["keyboard"]
