import random
from collections import Counter

import banks
import questions
from questions import TOPICS, assign_topics, enabled_topics, make_questions


def test_default_is_every_built_in_topic_and_no_custom_ones(monkeypatch):
    zoo = banks.TopicBank("zoo", "Zoo", "tip", (1, 2, 3), "add", False)
    zoo.entries.append(object())
    monkeypatch.setitem(questions.LIBRARY.topics, "zoo", zoo)
    assert enabled_topics(None) == list(TOPICS)


def test_enabled_topics_drops_unknown_ids_and_keeps_built_in_order(monkeypatch):
    zoo = banks.TopicBank("zoo", "Zoo", "tip", (1, 2, 3), "add", False)
    zoo.entries.append(object())
    monkeypatch.setitem(questions.LIBRARY.topics, "zoo", zoo)
    assert enabled_topics(["zoo", "area", "gone", "division"]) == ["division", "area", "zoo"]


def test_enabled_topics_never_comes_back_empty():
    assert enabled_topics([]) == list(TOPICS)
    assert enabled_topics(["gone"]) == list(TOPICS)
    assert enabled_topics("junk") == list(TOPICS)


def test_remainders_is_not_a_choosable_topic():
    assert "remainders" not in enabled_topics(["remainders", "area"])


def test_dig_sites_spread_evenly():
    for k in range(1, 9):
        topics = list(TOPICS[:k]) if k <= len(TOPICS) else list(TOPICS) + ["zoo"]
        for seed in range(20):
            got = assign_topics(topics, 14, random.Random(seed))
            counts = Counter(got)
            assert len(got) == 14 and set(got) == set(topics)
            assert max(counts.values()) - min(counts.values()) <= 1


def test_the_extra_dig_sites_are_not_always_the_first_topics():
    firsts = {tuple(sorted(t for t, n in Counter(assign_topics(list(TOPICS), 15, random.Random(s))).items() if n == 3))
              for s in range(30)}
    assert len(firsts) > 1


def test_final_challenge_only_uses_the_enabled_topics():
    qs = make_questions(None, 1, 14, random.Random(1), topics=["area", "units"])
    assert {q.topic for q in qs} == {"area", "units"}
