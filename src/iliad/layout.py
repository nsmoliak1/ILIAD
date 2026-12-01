"""Paths of the per-run output tree."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from iliad.prompt.policy import PHASES


@dataclass(frozen=True)
class RunLayout:
    """One run folder: `<runs>/<endpoint>/<YYYYMMDD_HHMM>[_<label>]/`."""

    root: Path

    @classmethod
    def new(cls, runs_dir: Path, endpoint: str, label: str = "") -> RunLayout:
        """A fresh, not yet existing run folder."""
        stem = datetime.now().strftime("%Y%m%d_%H%M") + (f"_{label}" if label else "")
        root = Path(runs_dir) / endpoint / stem
        suffix = 1
        while root.exists():
            suffix += 1
            root = Path(runs_dir) / endpoint / f"{stem}_{suffix}"
        root.mkdir(parents=True)
        return cls(root)

    def phase(self, phase: str) -> Path:
        """Folder of one LLM phase, e.g. `1_assemble`."""
        return self.root / f"{PHASES.index(phase)}_{phase}"

    def prompt_package(self, phase: str) -> Path:
        """What the LLM read in this phase."""
        return self.phase(phase) / "prompt_package"

    def llm(self, phase: str) -> Path:
        """The LLM request and reply of this phase."""
        return self.phase(phase) / "llm"

    def cards(self, phase: str) -> Path:
        """Cards the LLM authored in this phase."""
        return self.phase(phase) / "cards.ndjson"

    def model(self, phase: str, hypothesis_id: str) -> Path:
        """Validation results of one card fitted in this phase."""
        return self.phase(phase) / "models" / hypothesis_id

    @property
    def submission(self) -> Path:
        """The TDC submission; the only output that touches the test set."""
        return self.root / "submission"
