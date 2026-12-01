"""Version-stamped on-disk cache of computed descriptor values, one folder per endpoint."""

from __future__ import annotations

import hashlib
import json
import math
import os
import time
import uuid
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import mordred
import networkx
import numpy
import pandas as pd
import rdkit

FORMAT_VERSION = 1
# Bump when a change to the descriptor code alters any computed value, so older caches are refused.
DESCRIPTOR_CODE_VERSION = 1
_RECORDS_FILE = "descriptors.ndjson"
_MANIFEST_FILE = "manifest.json"
_REPLACE_ATTEMPTS = 5


class CacheVersionError(RuntimeError):
    """The cache on disk was written by different descriptor software than is installed."""


class DescriptorCache:
    """Descriptor values keyed by (endpoint, Drug_ID, SMILES) and expression; written once per value.

    One instance per endpoint and process: a flush rewrites the file from this instance's records.
    """

    def __init__(self, root: Path, endpoint: str) -> None:
        self.endpoint = endpoint
        self.dir = Path(root) / endpoint
        self._records: dict[str, dict[str, Any]] | None = None
        self._dirty = False
        self.rows_requested = 0
        self.rows_from_cache = 0
        self.rows_computed = 0
        self.compute_seconds = 0.0

    @staticmethod
    def expected_manifest() -> dict[str, Any]:
        """Manifest describing the software that computes the values."""
        return {
            "format": FORMAT_VERSION,
            "descriptor_code": DESCRIPTOR_CODE_VERSION,
            "rdkit": rdkit.__version__,
            "mordred": mordred.__version__,
            "numpy": numpy.__version__,
            "networkx": networkx.__version__,
            "fragment_rule": "largest_fragment",
        }

    def key(self, drug_id: str, smiles: str) -> str:
        """Molecule key."""
        return hashlib.sha256(f"{self.endpoint}||{drug_id}||{smiles}".encode()).hexdigest()

    def lookup(self, keys: list[str], columns: list[str]) -> tuple[pd.DataFrame, list[bool]]:
        """Cached values for `columns` (NaN where absent) and, per row, whether every column was cached."""
        records = self._load()
        rows: list[dict[str, Any]] = []
        complete: list[bool] = []
        for key in keys:
            values = records.get(key, {}).get("descriptors", {})
            rows.append({c: values[c] for c in columns if c in values})
            complete.append(all(c in values for c in columns))
        frame = pd.DataFrame(rows, columns=columns, index=range(len(keys)), dtype=float)
        return frame, complete

    def store(self, key: str, drug_id: str, smiles: str, values: Mapping[str, float]) -> None:
        """Add values for one molecule; columns already cached are left untouched."""
        records = self._load()
        record = records.setdefault(key, {"molecule_key": key, "drug_id": drug_id, "smiles": smiles, "descriptors": {}})
        cached = record["descriptors"]
        for column, value in values.items():
            if column not in cached:
                missing = value is None or (isinstance(value, float) and not math.isfinite(value))
                cached[column] = None if missing else value
                self._dirty = True

    def flush(self) -> None:
        """Write the cache to disk if anything was added."""
        if not self._dirty:
            return
        self.dir.mkdir(parents=True, exist_ok=True)
        _write_atomic(self.dir / _MANIFEST_FILE, json.dumps(self.expected_manifest(), indent=2) + "\n")
        lines = [json.dumps(self._records[key], ensure_ascii=True) for key in sorted(self._records)]
        _write_atomic(self.dir / _RECORDS_FILE, "\n".join(lines) + "\n")
        self._dirty = False

    def _load(self) -> dict[str, dict[str, Any]]:
        if self._records is not None:
            return self._records
        records: dict[str, dict[str, Any]] = {}
        records_path = self.dir / _RECORDS_FILE
        if records_path.exists():
            manifest_path = self.dir / _MANIFEST_FILE
            found = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else None
            if found != self.expected_manifest():
                raise CacheVersionError(
                    f"The descriptor cache in {self.dir} was built with different software ({found}) from what is "
                    f"installed now ({self.expected_manifest()}). Delete that folder and it will be rebuilt."
                )
            with records_path.open(encoding="utf-8") as handle:
                for line in handle:
                    if line.strip():
                        record = json.loads(line)
                        records[record["molecule_key"]] = record
        self._records = records
        return records


def _write_atomic(path: Path, text: str) -> None:
    """Write via a uniquely named temporary file, retrying the rename when Windows holds the target open."""
    tmp = path.with_name(f"{path.name}.{os.getpid()}.{uuid.uuid4().hex[:8]}.tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    for attempt in range(_REPLACE_ATTEMPTS):
        try:
            tmp.replace(path)
            return
        except PermissionError:
            if attempt == _REPLACE_ATTEMPTS - 1:
                tmp.unlink(missing_ok=True)
                raise
            time.sleep(0.05 * (attempt + 1))
