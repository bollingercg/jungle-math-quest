"""Explorer profiles and settings behave the same whether they live in files (desktop) or in the
browser's localStorage (the pygbag web build)."""
import json
import os

import pytest

import profiles
from profiles import BrowserBackend, FileBackend, Store


class FakeStorage:
    """The bits of a browser's localStorage the game uses (getItem returns None when missing, like pygbag)."""

    def __init__(self):
        self.items = {}

    def getItem(self, key):
        return self.items.get(key)

    def setItem(self, key, value):
        self.items[key] = value

    def removeItem(self, key):
        self.items.pop(key, None)

    def key(self, i):
        return list(self.items)[i]

    @property
    def length(self):
        return len(self.items)


@pytest.fixture(params=["files", "browser"])
def store(request, tmp_path):
    if request.param == "files":
        return Store(tmp_path, FileBackend())
    return Store(profiles.HERE, BrowserBackend(FakeStorage()))


def reopen(store):
    """A fresh Store over the same saved data, like closing and reopening the game."""
    return Store(store.root, store.backend)


def test_create_save_reload_and_delete(store):
    mia = store.create("Mia", avatar="owl", color=3)
    leo = store.create("Leo")
    mia["stats"]["answered"] = 7
    mia["topics"] = ["area", "rounding"]
    assert store.save(mia)
    again = reopen(store).load()
    assert [p["name"] for p in again] == ["Mia", "Leo"]
    assert again[0]["stats"]["answered"] == 7 and again[0]["topics"] == ["area", "rounding"]
    assert store.delete(leo)
    assert [p["name"] for p in reopen(store).load()] == ["Mia"]
    assert store.create("Kai")["id"] == "p-0002"                    # ids keep counting up from what is left


def test_the_pin_and_settings_survive_a_restart(store):
    assert store.set_pin("1234")
    store.settings["sound"] = False
    store.settings["help_seen"] = True
    store.save_settings()
    again = reopen(store)
    assert again.has_pin and again.check_pin("1234") and not again.check_pin("0000")
    assert again.settings["sound"] is False and again.settings["help_seen"] is True


def test_a_game_saved_in_a_profile_comes_back(store):
    p = store.create("Mia")
    p["saves"]["jungle"] = {"level": 2, "found": [True] + [False] * 13, "relic_topics": ["area"] * 14}
    store.save(p)
    assert reopen(store).load()[0]["saves"]["jungle"]["found"][0] is True


def test_nothing_to_load_means_no_profiles_and_no_old_save_to_migrate(store):
    assert store.load() == []
    assert store.migrate() is None


def test_browser_keys_do_not_depend_on_where_the_game_is_installed():
    storage = FakeStorage()
    backend = BrowserBackend(storage)
    backend.write(os.path.join(profiles.HERE, "profiles", "p-0001.json"), {"name": "Mia"})
    backend.write(os.path.join(profiles.HERE, "settings.json"), {"sound": True})
    assert sorted(storage.items) == ["jrq:profiles/p-0001.json", "jrq:settings.json"]
    assert json.loads(storage.items["jrq:settings.json"]) == {"sound": True}


def test_a_damaged_entry_is_left_alone_and_reads_as_nothing():
    storage = FakeStorage()
    storage.setItem("jrq:profiles/p-0001.json", "{not json")
    storage.setItem("jrq:profiles/p-0002.json", json.dumps({"name": "Leo"}))
    backend = BrowserBackend(storage)
    store = Store(profiles.HERE, backend)
    assert [p["name"] for p in store.load()] == ["Leo"]
    assert storage.getItem("jrq:profiles/p-0001.json") == "{not json"


def test_a_full_or_blocked_browser_store_reports_failure_instead_of_crashing():
    class Blocked(FakeStorage):
        def setItem(self, key, value):
            raise RuntimeError("QuotaExceededError")

    store = Store(profiles.HERE, BrowserBackend(Blocked()))
    assert store.save({"id": "p-0001", "name": "Mia"}) is False
    assert store.save_settings() is False


def test_the_default_backend_is_files_on_a_desktop():
    assert isinstance(Store().backend, FileBackend)
