import json
import os

import profiles
from profiles import Store

OLD_SAVE = {"autumn": {"level": 2, "found": [True, False, True], "challenge_found": [True, False],
                       "stars": 12, "answered": 19, "right_first": 11},
            "jungle": {"level": 1, "found": [True], "challenge_found": [False, False],
                       "stars": 3, "answered": 3, "right_first": 3}}


def test_old_save_becomes_player_1(tmp_path):
    (tmp_path / "save.json").write_text(json.dumps(OLD_SAVE))
    [p] = Store(tmp_path).load()
    assert (p["id"], p["name"]) == ("p-0001", "Player 1")
    assert p["saves"] == OLD_SAVE
    s = p["stats"]
    assert (s["answered"], s["right_first"], s["relics"], s["challenge_relics"]) == (22, 14, 3, 1)
    assert not (tmp_path / "save.json").exists()
    assert (tmp_path / "save.json.migrated").exists()


def test_migration_only_happens_once(tmp_path):
    (tmp_path / "save.json").write_text(json.dumps(OLD_SAVE))
    store = Store(tmp_path)
    store.load()
    store.create("Mia")
    (tmp_path / "save.json").write_text(json.dumps(OLD_SAVE))   # a stray old save turns up again
    assert [p["name"] for p in store.load()] == ["Player 1", "Mia"]


def test_no_old_save_means_no_profiles(tmp_path):
    assert Store(tmp_path).load() == []


def test_create_save_and_reload(tmp_path):
    store = Store(tmp_path)
    mia = store.create("  Mia ", avatar="owl", color=3)
    leo = store.create("Leo")
    assert (mia["id"], leo["id"]) == ("p-0001", "p-0002")
    mia["saves"]["jungle"] = {"level": 1}
    profiles.record_answer(mia, "division", True)
    profiles.record_answer(mia, "division", False)
    store.save(mia)
    again = {p["id"]: p for p in Store(tmp_path).load()}
    assert again["p-0001"]["name"] == "Mia"
    assert again["p-0001"]["avatar"] == "owl"
    assert again["p-0001"]["saves"] == {"jungle": {"level": 1}}
    assert again["p-0001"]["stats"]["topics"] == {"division": [2, 1]}


def test_ids_keep_counting_and_rename_keeps_the_file(tmp_path):
    store = Store(tmp_path)
    a = store.create("A")
    store.create("B")
    a["name"] = "Ava"
    store.save(a)
    assert sorted(os.listdir(tmp_path / "profiles")) == ["p-0001.json", "p-0002.json"]
    store.delete(a)
    assert store.create("C")["id"] == "p-0003"


def test_unreadable_profile_is_skipped_not_deleted(tmp_path):
    store = Store(tmp_path)
    store.create("Mia")
    bad = tmp_path / "profiles" / "p-0002.json"
    bad.write_text("{not json")
    assert [p["name"] for p in store.load()] == ["Mia"]
    assert bad.exists()


def test_missing_fields_get_defaults(tmp_path):
    (tmp_path / "profiles").mkdir()
    (tmp_path / "profiles" / "p-0001.json").write_text(json.dumps(
        {"name": "Kai", "avatar": "dragon", "color": 99, "last_rank": 7, "stats": {"wins": 2}}))
    [p] = Store(tmp_path).load()
    assert p["avatar"] == profiles.AVATARS[0]
    assert (p["color"], p["last_rank"], p["rank_lock"]) == (0, 1, None)
    assert p["stats"]["wins"] == 2 and p["stats"]["answered"] == 0


def test_name_rules(tmp_path):
    store = Store(tmp_path)
    mia = store.create("Mia")
    everyone = store.load()
    assert store.name_problem("   ", everyone)
    assert store.name_problem("x" * 13, everyone)
    assert store.name_problem("MIA", everyone)
    assert store.name_problem("mia", everyone, exclude=mia["id"]) == ""   # renaming yourself is fine
    assert store.name_problem("Leo", everyone) == ""


def test_pin(tmp_path):
    store = Store(tmp_path)
    assert not store.has_pin and not store.check_pin("1234")
    store.set_pin("1234")
    again = Store(tmp_path)
    assert again.has_pin
    assert again.check_pin("1234")
    assert not again.check_pin("4321")
    assert "1234" not in (tmp_path / "settings.json").read_text()


def test_deleting_settings_resets_pin_but_keeps_profiles(tmp_path):
    store = Store(tmp_path)
    store.create("Mia")
    store.set_pin("1234")
    store.settings["sound"] = False
    store.save_settings()
    os.remove(tmp_path / "settings.json")
    again = Store(tmp_path)
    assert not again.has_pin and again.settings["sound"] is True
    assert [p["name"] for p in again.load()] == ["Mia"]


def test_relic_and_win_stats():
    p = {"stats": profiles.blank_stats()}
    profiles.record_relic(p)
    profiles.record_relic(p, challenge=True)
    profiles.record_win(p)
    assert (p["stats"]["relics"], p["stats"]["challenge_relics"], p["stats"]["wins"]) == (1, 1, 1)


def test_new_profile_uses_the_default_topics_until_a_grown_up_changes_them(tmp_path):
    store = Store(tmp_path)
    p = store.create("Mia")
    assert p["topics"] is None
    p["topics"] = ["area", "zoo"]
    store.save(p)
    assert store.load()[0]["topics"] == ["area", "zoo"]


def test_bad_topics_field_falls_back_to_default(tmp_path):
    for junk in ("area", 5, {"a": 1}, ["area", 3]):
        assert profiles._clean({"name": "X", "topics": junk}, "p-0001")["topics"] is None
