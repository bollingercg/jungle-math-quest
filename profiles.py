"""Explorer profiles and the computer-wide settings for Jungle Relic Quest.

Each player has a profile file in profiles/ (profiles/p-0001.json, named by a
stable id so a rename never moves it) holding their saved game for each world,
lifetime stats (overall and per topic), and play preferences: the world and
rank they picked last, and an optional rank lock set by a grown-up.

settings.json holds what belongs to the computer, not a player: sound on / off,
fullscreen, and the grown-up PIN (hashed). Deleting settings.json resets the
PIN and those settings, and never touches the profiles.

No pygame in here, so it can be tested on its own.
"""
import hashlib
import json
import os
import re
import secrets
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NAME_MAX = 12
PER_PAGE = 12
# avatar keys: guide critters and relic sprites (game.py draws them)
AVATARS = ["toucan", "owl", "ghost", "idol", "scarab", "emerald", "coins",
           "acorn", "cat", "jack", "moon", "candycorn"]
COLORS = [(255, 110, 90), (255, 170, 40), (250, 220, 60), (90, 210, 110), (70, 200, 220),
          (90, 140, 255), (170, 110, 240), (240, 110, 200)]
RANKS = (1, 2)               # 1 = Explorer, 2 = Expert
_ID = re.compile(r"p-(\d{4,})\.json")
_PIN_ROUNDS = 100_000


def blank_stats():
    return {"answered": 0, "right_first": 0, "relics": 0, "challenge_relics": 0, "wins": 0, "topics": {}}


def _write_json(path, data):
    tmp = path + ".tmp"      # write then swap, so a crash can't leave half a file
    try:
        with open(tmp, "w") as f:
            json.dump(data, f)
        os.replace(tmp, path)
    except OSError:
        return False
    return True


def _read_json(path):
    try:
        with open(path) as f:
            data = json.load(f)
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _clean(p, pid):
    """Fill in anything missing from a profile file, so older or hand-edited files still load."""
    stats = blank_stats()
    if isinstance(p.get("stats"), dict):
        stats.update({k: v for k, v in p["stats"].items() if k in stats})
    if not isinstance(stats["topics"], dict):
        stats["topics"] = {}
    return {
        "id": pid,
        "name": str(p.get("name") or "Explorer")[:NAME_MAX],
        "avatar": p.get("avatar") if p.get("avatar") in AVATARS else AVATARS[0],
        "color": p.get("color") if type(p.get("color")) is int and 0 <= p["color"] < len(COLORS) else 0,
        "saves": p["saves"] if isinstance(p.get("saves"), dict) else {},
        "stats": stats,
        "last_world": p.get("last_world") if isinstance(p.get("last_world"), str) else None,
        "last_rank": p.get("last_rank") if p.get("last_rank") in RANKS else 1,
        "rank_lock": p.get("rank_lock") if p.get("rank_lock") in RANKS else None,
        # topic ids a grown-up turned on; None = every built-in topic and no custom ones
        "topics": p["topics"] if isinstance(p.get("topics"), list) and all(isinstance(t, str) for t in p["topics"]) else None,
    }


# ------------------------------------------------------------------ stats
def record_answer(p, topic, right_first):
    """One question finished (right, or out of tries)."""
    s = p["stats"]
    s["answered"] += 1
    s["right_first"] += bool(right_first)
    t = s["topics"].setdefault(topic, [0, 0])   # [answered, right on the first try]
    t[0] += 1
    t[1] += bool(right_first)


def record_relic(p, challenge=False):
    p["stats"]["challenge_relics" if challenge else "relics"] += 1


def record_win(p):
    p["stats"]["wins"] += 1


# --------------------------------------------------------------- backends
class FileBackend:
    """Profiles and settings as JSON files on disk (a desktop)."""

    def read(self, path):
        return _read_json(path)

    def write(self, path, data):
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
        except OSError:
            return False
        return _write_json(path, data)

    def names(self, directory):
        try:
            return os.listdir(directory)
        except OSError:
            return []

    def remove(self, path):
        try:
            os.remove(path)
        except OSError:
            return False
        return True

    def exists(self, path):
        return os.path.exists(path)

    def rename(self, src, dst):
        os.replace(src, dst)


class BrowserBackend:
    """The same, kept in the browser's localStorage: files in a web build are wiped when the page reloads.

    `storage` is window.localStorage (or anything with getItem, setItem, removeItem, key and length).
    Keys are the path inside the game folder, so they don't depend on where the build is installed.
    """
    PREFIX = "jrq:"

    def __init__(self, storage):
        self.storage = storage

    def _key(self, path):
        return self.PREFIX + (os.path.relpath(path, HERE) if os.path.isabs(path) else path)

    def read(self, path):
        try:
            data = json.loads(self.storage.getItem(self._key(path)))
        except (TypeError, ValueError):       # nothing there (None), or a damaged entry
            return None
        return data if isinstance(data, dict) else None

    def write(self, path, data):
        try:
            self.storage.setItem(self._key(path), json.dumps(data))
        except Exception:                      # full, or blocked (private browsing): the game keeps going
            return False
        return True

    def names(self, directory):
        prefix = self._key(directory) + "/"
        keys = (self.storage.key(i) for i in range(int(self.storage.length)))
        return [k[len(prefix):] for k in keys if k and k.startswith(prefix) and "/" not in k[len(prefix):]]

    def remove(self, path):
        if not self.exists(path):
            return False
        self.storage.removeItem(self._key(path))
        return True

    def exists(self, path):
        return self.storage.getItem(self._key(path)) is not None

    def rename(self, src, dst):
        self.storage.setItem(self._key(dst), self.storage.getItem(self._key(src)))
        self.storage.removeItem(self._key(src))


def default_backend():
    """Files on a desktop; localStorage when the game runs in a browser (pygbag)."""
    if sys.platform == "emscripten":
        import platform
        return BrowserBackend(platform.window.localStorage)
    return FileBackend()


# ------------------------------------------------------------------ store
class Store:
    """The profiles and settings.json under one root (the game's own folder, normally), kept by a backend."""

    def __init__(self, root=HERE, backend=None):
        self.root = root
        self.backend = backend or default_backend()
        self.dir = os.path.join(root, "profiles")
        self.settings_file = os.path.join(root, "settings.json")
        self.legacy_file = os.path.join(root, "save.json")
        self.settings = {"sound": True, "fullscreen": False}
        self.settings.update(self.backend.read(self.settings_file) or {})

    def _path(self, pid):
        return os.path.join(self.dir, f"{pid}.json")

    def _ids(self):
        names = self.backend.names(self.dir)
        return sorted((m[0][:-5] for m in map(_ID.fullmatch, names) if m), key=lambda s: int(s[2:]))

    def load(self):
        """Every readable profile, oldest first. Moves an old save.json in first."""
        self.migrate()
        out = []
        for pid in self._ids():
            data = self.backend.read(self._path(pid))
            if data is not None:          # an unreadable file is left alone, not deleted
                out.append(_clean(data, pid))
        return out

    def save(self, p):
        return self.backend.write(self._path(p["id"]), p)

    def name_problem(self, name, profiles, exclude=None):
        """Why this name can't be used ("" if it can)."""
        name = name.strip()
        if not name:
            return "Type a name first."
        if len(name) > NAME_MAX:
            return f"Names can be up to {NAME_MAX} letters."
        if any(p["name"].casefold() == name.casefold() for p in profiles if p["id"] != exclude):
            return f"There's already an explorer called {name}."
        return ""

    def create(self, name, avatar=AVATARS[0], color=0):
        ids = self._ids()
        pid = f"p-{int(ids[-1][2:]) + 1 if ids else 1:04d}"
        p = _clean({"name": name.strip(), "avatar": avatar, "color": color}, pid)
        self.save(p)
        return p

    def delete(self, p):
        return self.backend.remove(self._path(p["id"]))

    def migrate(self):
        """The first time, the old one-file save.json becomes the first profile, "Player 1"."""
        if self._ids() or not self.backend.exists(self.legacy_file):
            return None
        saves = self.backend.read(self.legacy_file) or {}
        p = _clean({"name": "Player 1", "saves": saves}, "p-0001")
        s = p["stats"]
        for d in saves.values():           # lifetime stats start from what the saves already show
            if isinstance(d, dict):
                s["answered"] += int(d.get("answered", 0) or 0)
                s["right_first"] += int(d.get("right_first", 0) or 0)
                s["relics"] += sum(bool(v) for v in d.get("found", []))
                s["challenge_relics"] += sum(bool(v) for v in d.get("challenge_found", []))
                if d.get("level") in RANKS:
                    p["last_rank"] = d["level"]
        p["last_world"] = next(iter(saves), None)   # open on a world with a game to continue
        if not self.save(p):
            return None
        self.backend.rename(self.legacy_file, self.legacy_file + ".migrated")   # kept, just in case
        return p

    # -------------------------------------------------------- settings
    def save_settings(self):
        return self.backend.write(self.settings_file, self.settings)

    @property
    def has_pin(self):
        pin = self.settings.get("pin")
        return isinstance(pin, dict) and "salt" in pin and "hash" in pin

    def set_pin(self, pin):
        salt = secrets.token_bytes(16)
        self.settings["pin"] = {"salt": salt.hex(), "hash": _hash(pin, salt)}
        return self.save_settings()

    def check_pin(self, pin):
        if not self.has_pin:
            return False
        stored = self.settings["pin"]
        try:
            salt = bytes.fromhex(stored["salt"])
        except (TypeError, ValueError):
            return False
        return secrets.compare_digest(_hash(pin, salt), str(stored["hash"]))


def _hash(pin, salt):
    return hashlib.pbkdf2_hmac("sha256", pin.encode(), salt, _PIN_ROUNDS).hex()
