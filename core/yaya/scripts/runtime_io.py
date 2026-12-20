"""Shared UTF-8 JSON and filesystem checks used by the local helpers."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def loads_unique(text):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result
    return json.loads(text, object_pairs_hook=pairs)


def strict_json(path):
    return loads_unique(Path(path).read_bytes().decode("utf-8-sig"))


def read_object(path):
    """Load an object from a UTF-8 runtime configuration file."""
    value = loads_unique(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{Path(path).name} must contain an object")
    return value


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, ensure_ascii=True, indent=2)
        stream.write("\n")


def is_link(path):
    return (path.is_symlink() or (hasattr(path, "is_junction") and path.is_junction())
            or (path.exists() and bool(getattr(path.lstat(), "st_file_attributes", 0) & 0x400)))


class JsonParser(argparse.ArgumentParser):
    def error(self, message):
        emit({"status": "error", "error": message})
        raise SystemExit(2)


def emit(value):
    print(json.dumps(value, ensure_ascii=True, indent=2))
