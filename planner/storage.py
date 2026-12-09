"""Tiny JSON-file persistence layer.

Each collection is one JSON file in ./db. Data is loaded once into memory
(O(1) lookups), and every mutation is written through atomically
(temp file + os.replace) so a crash never leaves a half-written file.
"""
import json
import os
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

DB_DIR = Path(os.environ.get("PLANNER_DB_DIR", Path(__file__).resolve().parent.parent / "db"))
OUT_DIR = Path(os.environ.get("PLANNER_OUT_DIR", Path(__file__).resolve().parent.parent / "out"))


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def new_id() -> str:
    return uuid.uuid4().hex


class Collection:
    """A dict of id -> record, persisted to <db>/<name>.json."""

    def __init__(self, name: str):
        self._path = DB_DIR / f"{name}.json"
        self._lock = threading.RLock()
        self._data = {}
        DB_DIR.mkdir(parents=True, exist_ok=True)
        if self._path.exists():
            with open(self._path, encoding="utf-8") as f:
                self._data = json.load(f)

    @property
    def lock(self):
        return self._lock

    def get(self, key):
        return self._data.get(key)

    def values(self):
        return list(self._data.values())

    def put(self, key, record):
        with self._lock:
            self._data[key] = record
            self._flush()

    def _flush(self):
        tmp = self._path.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2)
        os.replace(tmp, self._path)


# One lock guards every check-then-write sequence across collections.
LOCK = threading.RLock()

# Shared collections (loaded once per process).
users = Collection("users")
teams = Collection("teams")
boards = Collection("boards")
tasks = Collection("tasks")
