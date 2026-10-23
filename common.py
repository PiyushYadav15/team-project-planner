"""Validation and JSON helpers shared by the API implementations."""
import json
from datetime import datetime, timezone


def parse_request(request):
    if not isinstance(request, str):
        raise ValueError("request must be a JSON string")
    try:
        data = json.loads(request)
    except (json.JSONDecodeError, TypeError) as exc:
        raise ValueError("request must contain valid JSON") from exc
    if not isinstance(data, dict):
        raise ValueError("request JSON must be an object")
    return data


def response(data):
    return json.dumps(data, ensure_ascii=False)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def required(data, key):
    value = data.get(key)
    if value is None or (isinstance(value, str) and not value.strip()):
        raise ValueError(f"'{key}' is required")
    return value


def bounded_text(data, key, maximum, *, optional=False):
    value = data.get(key, "" if optional else None)
    if value is None:
        raise ValueError(f"'{key}' is required")
    if not isinstance(value, str):
        raise ValueError(f"'{key}' must be a string")
    if not optional and not value.strip():
        raise ValueError(f"'{key}' is required")
    if len(value) > maximum:
        raise ValueError(f"'{key}' must be at most {maximum} characters")
    return value


def find_by_id(records, identifier, kind):
    item = next((x for x in records if str(x.get("id")) == str(identifier)), None)
    if item is None:
        raise ValueError(f"{kind} with id '{identifier}' was not found")
    return item
