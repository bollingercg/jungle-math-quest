"""Which topic each dig site gets: chosen per game from the explorer's enabled topics, then saved."""
import os
from collections import Counter

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import art
import questions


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
    return g


def start(g, topics):
    g.profile["topics"] = topics
    g.start_game(1)


def test_default_game_has_every_built_in_topic_twice(g):
    start(g, None)
    assert Counter(g.relic_topics) == {t: 2 for t in questions.TOPICS}


def test_only_enabled_topics_are_used_and_spread_evenly(g):
    start(g, ["area", "units", "factors"])
    counts = Counter(g.relic_topics)
    assert len(g.relic_topics) == len(g.w.relics) == 14
    assert set(counts) == {"area", "units", "factors"}
    assert max(counts.values()) - min(counts.values()) <= 1


def test_dig_site_topic_follows_the_game_topics(g):
    start(g, ["area", "units"])
    for pos, i in g.w.site_relic.items():
        assert g.site_topic(pos) == g.relic_topics[i]
    assert {g.site_topic(pos) for pos in g.w.challenge_sites} == {questions.CHALLENGE_TOPIC}


def test_final_challenge_mixes_the_games_topics(g):
    start(g, ["area", "units"])
    assert set(g.final_topics()) == {"area", "units"}


def test_topics_are_fixed_for_the_life_of_a_game(g):
    start(g, ["area", "units"])
    g.found[0], g.stars = True, 1
    topics = list(g.relic_topics)
    g.autosave()
    g.profile["topics"] = ["division"]          # a grown-up changes their mind mid-game
    g.set_world(1)
    g.set_world(0)
    assert g.load_game()
    assert g.relic_topics == topics


def test_a_save_without_matching_topics_is_not_usable(g):
    start(g, ["area"])
    g.found[0], g.stars = True, 1
    g.save_game()
    saved = g.saves[g.w.key]
    for broken in (lambda: saved.pop("relic_topics"), lambda: saved.update(relic_topics=saved["relic_topics"][:-1]),
                   lambda: saved.update(relic_topics="area")):
        broken()
        g.set_world(1)
        g.set_world(0)
        assert g.load_game() is False
        assert g.relic_topics == [r[2] for r in g.w.relics]            # back to a clean state
        g.relic_topics = ["area"] * len(g.w.relics)
        g.found[0], g.stars = True, 1
        g.save_game()
        saved = g.saves[g.w.key]


def test_a_saved_topic_that_no_longer_exists_falls_back_site_by_site(g):
    start(g, ["area"])
    g.found[0], g.stars = True, 1
    g.save_game()
    g.saves[g.w.key]["relic_topics"][3] = "gone"
    g.saves[g.w.key]["relic_topics"][4] = questions.CHALLENGE_TOPIC     # not allowed on a relic site
    g.set_world(1)
    g.set_world(0)
    assert g.load_game()
    assert g.relic_topics[3] == g.w.relics[3][2] and g.relic_topics[4] == g.w.relics[4][2]
    assert g.relic_topics[0] == "area"


def test_custom_topic_gets_its_color(monkeypatch):
    import game
    import banks
    zoo = banks.TopicBank("zoo", "Zoo", "tip", banks.COLORS["green"], "add", False)
    zoo.entries.append(object())
    monkeypatch.setitem(questions.LIBRARY.topics, "zoo", zoo)
    monkeypatch.setitem(art.TOPIC_COLOR, "zoo", None)
    game.register_topic_colors()
    assert art.TOPIC_COLOR["zoo"] == banks.COLORS["green"]


def test_hud_and_stats_draw_with_a_short_topic_list(g):
    start(g, ["area"])
    g.scene = "map"
    g.draw_hud()
    g.profile["stats"]["topics"] = {"area": [3, 2], "gone": [1, 1]}
    g.chosen, g.scene = g.profile, "explorer"
    g.draw_explorer()


def test_short_names_match_the_old_hud_legend():
    import game
    assert [game.short_name(t) for t in questions.TOPICS] == [
        "Division", "Perimeter", "Area", "Radius", "Units", "Equations", "Factors"]


def open_topics(g):
    g.chosen, g.scene, g.topics_cursor, g.topics_msg = g.profile, "topics", 0, ""


def press(g, key):
    import pygame
    g.event_topics(pygame.event.Event(pygame.KEYDOWN, key=key))


def test_topics_screen_toggles_and_saves_for_that_explorer(g):
    import pygame
    open_topics(g)
    g.draw_topics()
    press(g, pygame.K_SPACE)                                   # cursor is on Division
    assert g.profile["topics"] == [t for t in questions.TOPICS if t != "division"]
    assert g.store.load()[0]["topics"] == g.profile["topics"]
    press(g, pygame.K_SPACE)
    assert "division" in g.profile["topics"]


def test_topics_screen_will_not_turn_off_the_last_topic(g):
    import pygame
    g.profile["topics"] = ["division"]
    open_topics(g)
    press(g, pygame.K_SPACE)
    assert g.profile["topics"] == ["division"] and g.topics_msg
    g.draw_topics()


def test_topics_screen_moves_with_the_arrows_and_leaves_with_escape(g):
    import pygame
    open_topics(g)
    press(g, pygame.K_DOWN)
    press(g, pygame.K_DOWN)
    assert g.topics_cursor == 2
    press(g, pygame.K_UP)
    press(g, pygame.K_UP)
    press(g, pygame.K_UP)
    assert g.topics_cursor == len(g.topic_rows()) - 1             # wraps
    press(g, pygame.K_ESCAPE)
    assert g.scene == "explorer"


def test_mouse_click_toggles_a_topic(g):
    import pygame
    open_topics(g)
    g.draw_topics()
    rect, action = next((r, a) for r, a in g.buttons if a == ("topic", "area"))
    g.event_topics(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center))
    assert "area" not in g.profile["topics"]


def test_a_game_with_a_custom_topic_enabled_uses_it(g):
    start(g, [*questions.TOPICS, "rounding"])
    assert "rounding" in g.relic_topics
    pos = next(p for p, i in g.w.site_relic.items() if g.relic_topics[i] == "rounding")
    ch = __import__("game").Challenge(g.site_topic(pos), 1, 3, site=pos)
    assert {q.topic for q in ch.questions} == {"rounding"}


def test_explorer_screen_has_a_topics_button(g):
    g.chosen, g.scene = g.profile, "explorer"
    g.draw_explorer()
    assert any(a == "topics" for _, a in g.buttons)


def test_long_topic_names_draw_on_every_screen(g):
    start(g, [*questions.TOPICS, "place_value"])
    g.profile["stats"]["topics"] = {"place_value": [4, 3], "area": [2, 2]}
    g.scene = "map"
    g.draw_hud()
    g.scene = "title"
    g.draw_title()
    open_topics(g)
    g.draw_topics()
    g.scene = "explorer"
    g.draw_explorer()
    import game
    assert game.fit_size("x" * 200, 100) == 14 and game.fit_size("Area", 400) == 28


def test_stats_rows_shrink_to_fit_instead_of_being_cut_off():
    import game
    for n in (1, 5, 8, 11, 14, 20):
        step = game.stat_row_step(n)
        assert 186 + n * step <= 566 and step <= 34
    assert game.stat_row_step(5) == 34


def test_stats_screen_lists_every_topic_played(g, monkeypatch):
    import banks
    for i in range(6):
        t = banks.TopicBank(f"c{i}", f"Custom {i}", "tip", banks.COLORS["green"], "add", False)
        t.entries.append(object())
        monkeypatch.setitem(questions.LIBRARY.topics, f"c{i}", t)
        monkeypatch.setitem(questions.TOPIC_INFO, f"c{i}", (f"Custom {i}", "tip"))
        monkeypatch.setitem(art.TOPIC_COLOR, f"c{i}", banks.COLORS["green"])
    g.profile["stats"]["topics"] = {t: [2, 1] for t in [*questions.TOPICS, "remainders", *(f"c{i}" for i in range(6))]}
    assert len(g.stat_topics(g.profile["stats"])) == 14
    g.chosen, g.scene = g.profile, "explorer"
    g.draw_explorer()


def many_custom_topics(monkeypatch, n):
    import banks
    for i in range(n):
        t = banks.TopicBank(f"m{i:02d}", f"More {i}", "tip", banks.COLORS["green"], "add", False)
        t.entries.append(object())
        monkeypatch.setitem(questions.LIBRARY.topics, t.topic, t)
        monkeypatch.setitem(questions.TOPIC_INFO, t.topic, (t.name, "tip"))
        monkeypatch.setitem(art.TOPIC_COLOR, t.topic, banks.COLORS["green"])


def test_topics_past_the_first_page_can_be_reached_and_toggled(g, monkeypatch):
    many_custom_topics(monkeypatch, 12)
    n = len(questions.topic_choices())
    assert n > 16
    open_topics(g)
    g.topics_cursor = n - 1
    g.draw_topics()
    assert ("topic", "m11") in [a for _, a in g.buttons]              # the last topic is on screen
    assert ("topic", "division") not in [a for _, a in g.buttons]     # and the first page is not
    press(g, __import__("pygame").K_SPACE)
    assert "m11" in g.profile["topics"]
    press(g, __import__("pygame").K_SPACE)
    assert "m11" not in g.profile["topics"]


def test_every_topic_is_on_some_page_exactly_once(g, monkeypatch):
    many_custom_topics(monkeypatch, 30)
    open_topics(g)
    seen = []
    for page_start in range(0, len(questions.topic_choices()), 16):
        g.topics_cursor = page_start
        g.buttons = []
        g.draw_topics()
        seen += [a[1] for _, a in g.buttons if isinstance(a, tuple)]
    assert seen == questions.topic_choices()


def test_a_seven_digit_answer_can_be_typed_and_drawn(g):
    import game
    import pygame
    g.challenge = game.Challenge(None, 1, 1)
    g.challenge.questions = [questions.Question("area", "Round 8,765,432 to the nearest million.", 9000000)]
    g.challenge.i = 0
    g.scene = "challenge"
    for digit in "9000000":
        g.event_challenge(pygame.event.Event(pygame.KEYDOWN, key=ord(digit), unicode=digit))
    assert g.challenge.input == "9000000"
    for digit in "123456":                                # an 8-digit answer is the most it takes
        g.event_challenge(pygame.event.Event(pygame.KEYDOWN, key=ord(digit), unicode=digit))
    assert len(g.challenge.input) == 8
    g.draw()
    g.event_challenge(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, unicode="\r"))
    assert g.challenge.state in ("ask", "reveal", "right")


# ------------------------------------------------------------------ the how-to guide
def key_event(g, scene_handler, key):
    import pygame
    getattr(g, scene_handler)(pygame.event.Event(pygame.KEYDOWN, key=key, unicode=""))


def test_first_visit_to_grown_ups_opens_the_guide_once(g):
    g.open_grownups()
    assert g.scene == "help" and g.store.settings["help_seen"] is True
    import profiles
    assert profiles._read_json(g.store.settings_file).get("help_seen") is True   # saved: survives a restart
    key_event(g, "event_help", __import__("pygame").K_ESCAPE)
    assert g.scene == "grownup"
    g.open_grownups()
    assert g.scene == "grownup"


def test_how_to_button_and_key_open_the_guide_and_escape_returns(g):
    import pygame
    g.store.settings["help_seen"] = True
    g.open_grownups()
    g.draw_grownup()
    action = next(a for _, a in g.buttons if a == "help")
    g.event_grownup(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1,
                                       pos=next(r for r, a in g.buttons if a == "help").center))
    assert g.scene == "help" and g.help_page == 0
    key_event(g, "event_help", pygame.K_ESCAPE)
    assert g.scene == "grownup"
    key_event(g, "event_grownup", pygame.K_h)
    assert g.scene == "help"


def test_guide_pages_turn_with_keys_buttons_and_tabs(g):
    import helptext
    import pygame
    g.help_page, g.scene = 0, "help"
    last = len(helptext.PAGES) - 1
    key_event(g, "event_help", pygame.K_RIGHT)
    assert g.help_page == 1
    key_event(g, "event_help", pygame.K_LEFT)
    key_event(g, "event_help", pygame.K_LEFT)
    assert g.help_page == 0                                   # does not wrap past the first page
    g.help_page = last
    key_event(g, "event_help", pygame.K_RIGHT)
    assert g.help_page == last
    g.draw_help()
    tab = next(r for r, a in g.buttons if a == ("tab", 2))
    g.event_help(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=tab.center))
    assert g.help_page == 2
    g.buttons = []
    g.draw_help()
    assert "next" in [a for _, a in g.buttons] and "prev" in [a for _, a in g.buttons]


def test_every_guide_page_draws(g):
    import helptext
    g.scene = "help"
    for i in range(len(helptext.PAGES)):
        g.help_page, g.buttons = i, []
        g.draw_help()
