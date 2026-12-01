"""Parsing of card rows from an LLM reply."""

from __future__ import annotations

import hashlib
import json
import logging
import re
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

REQUIRED_KEYS: frozenset[str] = frozenset({"hypothesis_id", "hypothesis_note", "descriptors"})
MAX_ID_LENGTH = 40
_ID_HASH_LENGTH = 8
_FENCE_LINES = {"```ndjson", "```json", "```"}
_UNSAFE_ID_CHARS = re.compile(r"[^A-Za-z0-9_.-]")


def parse_rows(text: str) -> list[str]:
    """Every card object in `text` as a compact one-line JSON string; the last copy of a repeated id wins.

    Accepts NDJSON, pretty-printed objects, a JSON array, fenced blocks or objects embedded in prose.
    Objects missing any of REQUIRED_KEYS are ignored; ids are made safe to use as folder names.
    """
    lines = text.replace("\r\n", "\n").split("\n")
    blob = "\n".join(line for line in lines if line.strip() not in _FENCE_LINES)
    decoder = json.JSONDecoder()
    rows: list[str] = []
    index = 0
    while index < len(blob):
        if blob[index] not in "{[":
            index += 1
            continue
        try:
            value, end = decoder.raw_decode(blob, index)
        except json.JSONDecodeError:
            index += 1
            continue
        for candidate in value if isinstance(value, list) else [value]:
            if isinstance(candidate, dict) and REQUIRED_KEYS.issubset(candidate):
                candidate["hypothesis_id"] = safe_id(candidate["hypothesis_id"])
                rows.append(json.dumps(candidate, ensure_ascii=False, separators=(",", ":")))
        index = end
    return _last_per_id(rows)


def safe_id(hypothesis_id: Any) -> str:
    """A folder-safe id: characters outside [A-Za-z0-9_.-] become "_", and long ids are capped with a hash."""
    text = _UNSAFE_ID_CHARS.sub("_", str(hypothesis_id))
    if text.strip(".") == "":
        text = f"card_{text}"
    if len(text) <= MAX_ID_LENGTH:
        return text
    digest = hashlib.sha1(text.encode("utf-8")).hexdigest()[:_ID_HASH_LENGTH]
    return f"{text[:MAX_ID_LENGTH - _ID_HASH_LENGTH - 1].rstrip('_')}_{digest}"


def _last_per_id(rows: list[str]) -> list[str]:
    last: dict[str, int] = {}
    for i, row in enumerate(rows):
        last[json.loads(row)["hypothesis_id"]] = i
    if len(last) < len(rows):
        logger.warning("The reply repeats some hypothesis ids; keeping the last version of each")
    return [row for i, row in enumerate(rows) if last[json.loads(row)["hypothesis_id"]] == i]


def read(path: Path) -> list[dict[str, Any]]:
    """Card objects from an NDJSON card file."""
    return [json.loads(row) for row in parse_rows(path.read_text(encoding="utf-8-sig"))]
