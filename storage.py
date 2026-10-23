"""Small JSON-file storage layer used by the planner services."""
import json
import os
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_DIR = ROOT / "db"
_LOCK = threading.RLock()


def _path(collection):
    DB_DIR.mkdir(parents=True, exist_ok=True)
    return DB_DIR / f"{collection}.json"


def read_all(collection):
    with _LOCK:
        path = _path(collection)
        if not path.exists():
            return []
        try:
            with path.open("r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, list):
                raise ValueError(f"Stored {collection} data must be a list")
            return data
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"Storage file for {collection} is corrupted") from exc


def write_all(collection, records):
    with _LOCK:
        path = _path(collection)
        temp = path.with_suffix(".tmp")
        with temp.open("w", encoding="utf-8") as f:
            json.dump(records, f, indent=2, ensure_ascii=False)
        os.replace(temp, path)


def new_id(records):
    existing = {str(item.get("id", "")) for item in records}
    number = 1
    while f"{number}" in existing:
        number += 1
    return str(number)
