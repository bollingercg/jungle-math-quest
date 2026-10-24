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


def test_an_old_save_without_topics_keeps_the_worlds_own(g):
    start(g, ["area"])
    g.found[0], g.stars = True, 1
    g.save_game()
    del g.saves[g.w.key]["relic_topics"]
    g.set_world(1)
    g.set_world(0)
    assert g.load_game()
    assert g.relic_topics == [r[2] for r in g.w.relics]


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
