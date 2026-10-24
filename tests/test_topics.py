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


def test_toggle_topic_turns_one_off_and_on_but_never_the_last_one(monkeypatch):
    from questions import toggle_topic
    saved = toggle_topic(None, "area")
    assert saved == [t for t in TOPICS if t != "area"]
    assert toggle_topic(saved, "area") == list(TOPICS)             # back in the usual order
    assert toggle_topic(["area"], "area") is None          # refused: at least one topic stays on
    assert toggle_topic(None, "nonsense") is None
    assert toggle_topic(None, "remainders") is None


def test_topic_choices_lists_built_in_then_custom_topics(monkeypatch):
    zoo = banks.TopicBank("zoo", "Zoo", "tip", (1, 2, 3), "add", False)
    zoo.entries.append(object())
    monkeypatch.setitem(questions.LIBRARY.topics, "zoo", zoo)
    got = questions.topic_choices()
    assert got[:len(TOPICS)] == list(TOPICS) and got[-1] == "zoo" and {"rounding", "place_value"} <= set(got)


def test_the_shipped_custom_topic_plays_end_to_end():
    assert "rounding" in questions.topic_choices()
    for level in (1, 2):
        qs = make_questions("rounding", level, 12, random.Random(level))
        assert len(qs) == 12 and {q.topic for q in qs} == {"rounding"}
    mixed = make_questions(None, 1, 14, random.Random(2), topics=["rounding", "area"])
    assert {q.topic for q in mixed} == {"rounding", "area"}


def test_place_value_bank_answers_match_the_arithmetic():
    """Every 'a ÷ b' or 'a × b' problem in the place-value bank, worked out independently."""
    import re
    bank = {e.id: e for e in questions.LIBRARY.topics["place_value"].entries}
    assert len(bank) == 34
    checked = 0
    for entry in bank.values():
        if entry.category not in ("divide", "multiply"):
            continue
        [item] = entry.make(1, random.Random(0))
        a, op, b = re.fullmatch(r"([\d,]+) ([÷×]) ([\d,]+)", item.prompt).groups()
        a, b = int(a.replace(",", "")), int(b.replace(",", ""))
        assert int(item.answer) == (a // b if op == "÷" else a * b), item.prompt
        checked += 1
    assert checked == 18


def test_estimation_groups_keep_their_three_parts_in_order():
    for pid in ("est-baseball", "est-mops", "est-jungle-park"):
        entry = next(e for e in questions.LIBRARY.topics["place_value"].entries if e.id == pid)
        a, b, c = entry.make(1, random.Random(0))
        assert [x.prompt[:6] for x in (a, b, c)] == ["Part A", "Part B", "Part C"]
        assert c.answer_type == "yes_no" and c.explain
        total = [int(n.replace(",", "")) for n in __import__("re").findall(r"[\d,]{5,}", b.prompt)]
        assert int(b.answer) == total[2] - total[0] - total[1], pid
    qs = make_questions("place_value", 1, 3, random.Random(5))
    assert len(qs) == 3


def test_other_topics_do_not_get_the_factors_tablet_text():
    q = make_questions("place_value", 1, 30, random.Random(1))
    assert all("Factor or multiple" not in str(x.diagram) for x in q)
