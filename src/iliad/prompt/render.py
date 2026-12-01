"""Rendering of the prompt package the LLM reads."""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Any

from iliad.endpoints import Endpoint
from iliad.prompt.policy import PhasePolicy, fragments

CORPUS = Path(__file__).resolve().parent / "corpus"
DOCS = CORPUS / "D_GLM"
DESCRIPTOR_REFERENCE = DOCS / "descriptor_docs" / "descriptor_referenceV1.md"

_ANNOTATION_LINE = re.compile(r"^\s*%%%.*$", flags=re.MULTILINE)
_SECTION_SPLIT = re.compile(r"\n\s*---\s*\n")
_FIELD_TOKEN = {"MAE": "MAE", "SPEARMAN": "Spearman", "AUROC": "AUROC", "AUPRC": "AUPRC"}
_DIRECTION = {"increase": "higher is better", "decrease": "lower is better"}


def readme(endpoint: Endpoint, policy: PhasePolicy, iteration: int) -> str:
    """The phase's README.md: role, dataset identity, reading evidence, phase instructions, output format."""
    template = _collapse_blank_lines(_ANNOTATION_LINE.sub("", _read(DOCS / "README.md")))
    identity = _dataset_identity(endpoint.name)
    text = template.replace("<!-- DATASET_IDENTITY_INJECT -->", identity)

    components = DOCS / "prompt_components"
    evidence = [_read(components / "PREAMBLE.md").strip()]
    evidence += [_read(DOCS / "fragments" / name).strip() for name in fragments(policy, endpoint.metric_key)]
    injects = {
        "ROLE_INJECT": _read(components / "ROLE.md").strip(),
        "PHASE_INJECT": _read(DOCS / "phase_components" / f"{policy.name}.md").strip(),
        "READING_EVIDENCE_INJECT": "\n\n".join(evidence),
        "SCRATCHPAD_INJECT": "",
        "OUTPUT_FORMAT_INJECT": _read(components / "OUTPUT_FORMAT.md").strip(),
    }
    for tag, content in injects.items():
        text = text.replace(f"<!-- {tag} -->", content.strip())

    target_metric = _identity_field(identity, "target_metric", "the target metric")
    text = text.replace("<target_metric>", _render_metric(target_metric))
    text = text.replace("<selection_metric>", _render_metric(endpoint.target_metric))
    text = text.replace("<target>", _identity_field(identity, "target", "the prediction target"))
    #note iteration is zero-based, so the phase instructions name the iteration after this one
    return text.replace("<CFG_NEXT_ITERATION>", str(iteration + 1))


def write_package(directory: Path, readme_text: str, tracker_records: list[dict[str, Any]]) -> None:
    """Write README.md, the descriptor reference and model_tracker.ndjson into `directory`."""
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "README.md").write_text(readme_text, encoding="utf-8", newline="\n")
    shutil.copyfile(DESCRIPTOR_REFERENCE, directory / DESCRIPTOR_REFERENCE.name)
    lines = [json.dumps(record, ensure_ascii=True) for record in tracker_records]
    (directory / "model_tracker.ndjson").write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8",
                                                    newline="\n")


def llm_message(directory: Path) -> str:
    """The single user message sent to the LLM: every package file in name order, each under a header."""
    files = sorted(p for p in directory.iterdir() if p.is_file())
    parts = [f"\n\n# === {p.name} ===\n\n{p.read_text(encoding='utf-8-sig')}\n" for p in files]
    return "".join(parts).lstrip("\n")


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _collapse_blank_lines(text: str) -> str:
    kept: list[str] = []
    previous_blank = False
    for line in text.splitlines():
        blank = line.strip() == ""
        if not (blank and previous_blank):
            kept.append(line)
        previous_blank = blank
    return "\n".join(kept).strip() + "\n"


def _dataset_identity(name: str) -> str:
    """The endpoint's section of the dataset summary."""
    needle = f"**dataset_code**: {name}"
    for section in _SECTION_SPLIT.split(_read(CORPUS / "dataset_summary.md")):
        if needle in section:
            return section.strip()
    return f"*[Model identity not found for dataset_code: {name}]*"


def _identity_field(identity: str, field: str, default: str) -> str:
    match = re.search(rf"\*\*{field}\*\*:\s*([^\n]+)", identity)
    value = match.group(1).strip() if match else ""
    return value or default


def _render_metric(raw: str) -> str:
    """`increase_AUROC` -> `AUROC (higher is better)`; anything else unchanged."""
    prefix, _, key = raw.partition("_")
    direction = _DIRECTION.get(prefix)
    if not key or direction is None:
        return raw
    return f"{_FIELD_TOKEN.get(key.upper(), key)} ({direction})"
