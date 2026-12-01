"""LLM client for any endpoint that speaks the Anthropic Messages API (Anthropic, DeepSeek)."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import anthropic

KEY_ENVIRONMENT_VARIABLE = "ILIAD_LLM_KEY"
_TOOL_KEYS = frozenset({"tools", "tool_choice", "mcp_servers", "container"})


@dataclass
class Reply:
    """One LLM reply."""

    text: str
    thinking: str | None
    usage: dict[str, int]
    stop_reason: str
    raw: dict[str, Any] = field(default_factory=dict)
    seconds: float = 0.0
    model: str = ""


class LLMCallError(RuntimeError):
    """The request failed; `partial` holds whatever of the reply had streamed in."""

    def __init__(self, message: str, partial: Reply | None) -> None:
        super().__init__(message)
        self.partial = partial


@dataclass(frozen=True)
class LLMSettings:
    """Where to send requests and what to send; see config_llm.py."""

    base_url: str
    model: str
    key_file: Path
    max_tokens: int
    temperature: float | None = None
    thinking: dict[str, Any] | None = None
    effort: str | None = None
    system: str | None = None


class LLMClient:
    """Sends one user message and returns the reply; the model is never given tools."""

    def __init__(self, settings: LLMSettings) -> None:
        self.settings = settings

    def payload(self, message: str) -> dict[str, Any]:
        """The request body, without the API key."""
        s = self.settings
        payload: dict[str, Any] = {
            "model": s.model,
            "max_tokens": s.max_tokens,
            "messages": [{"role": "user", "content": message}],
        }
        if s.system:
            payload["system"] = s.system
        if s.thinking is not None:
            payload["thinking"] = s.thinking
        if s.effort is not None:
            payload["output_config"] = {"effort": s.effort}
        if s.temperature is not None:
            payload["temperature"] = s.temperature
        assert not _TOOL_KEYS & set(payload), "requests must not give the model tools"
        return payload

    def complete(self, message: str) -> Reply:
        """Send the message and wait for the whole reply (streamed, so long replies do not time out)."""
        client = anthropic.Anthropic(base_url=self.settings.base_url, api_key=self.key())
        started = time.perf_counter()
        stream_manager = client.messages.stream(**self.payload(message))
        stream = None
        try:
            with stream_manager as stream:
                response = stream.get_final_message()
        except Exception as exc:
            snapshot = getattr(stream, "current_message_snapshot", None) if stream is not None else None
            partial = _reply(snapshot, time.perf_counter() - started) if snapshot is not None else None
            raise LLMCallError(f"{type(exc).__name__}: {exc}", partial) from exc
        return _reply(response, time.perf_counter() - started)

    def key(self) -> str:
        """The API key from the key file, else from ILIAD_LLM_KEY; raises when neither holds one."""
        path = self.settings.key_file
        if path.exists():
            key = path.read_text(encoding="utf-8-sig").strip()
            if key:
                return key
        key = os.environ.get(KEY_ENVIRONMENT_VARIABLE, "").strip()
        if key:
            return key
        raise RuntimeError(
            f"No API key found. Put it in {path} or set the environment variable {KEY_ENVIRONMENT_VARIABLE}."
        )


def _reply(response: Any, seconds: float) -> Reply:
    text: list[str] = []
    thinking: list[str] = []
    for block in getattr(response, "content", None) or []:
        kind = getattr(block, "type", None)
        if kind == "text":
            text.append(getattr(block, "text", ""))
        elif kind == "thinking":
            thinking.append(getattr(block, "thinking", "") or "")
    usage = getattr(response, "usage", None)
    thinking_text = "\n".join(t for t in thinking if t)
    return Reply(
        text="\n".join(text),
        thinking=thinking_text or None,
        usage={
            "input": int(getattr(usage, "input_tokens", 0) or 0),
            "output": int(getattr(usage, "output_tokens", 0) or 0),
        },
        stop_reason=getattr(response, "stop_reason", "") or "",
        raw=response.model_dump(mode="json") if hasattr(response, "model_dump") else {},
        seconds=seconds,
        model=getattr(response, "model", "") or "",
    )


def transcript(reply: Reply) -> str:
    """work.txt: the reasoning (when the provider returns it), then the answer."""
    sections = []
    if reply.thinking:
        sections += ["--- thinking ---", reply.thinking, ""]
    sections += ["--- assistant ---", reply.text, ""]
    return "\n".join(sections)


def write_exchange(directory: Path, payload: dict[str, Any], reply: Reply | None, manifest: dict[str, Any]) -> None:
    """Write work.txt, request.json, response.json and manifest.json for one LLM call."""
    directory.mkdir(parents=True, exist_ok=True)
    files: dict[str, Any] = {"request.json": payload, "manifest.json": manifest}
    if reply is not None:
        text = transcript(reply)
        (directory / "work.txt").write_text(text, encoding="utf-8", newline="\n")
        files["response.json"] = reply.raw
    for name, content in files.items():
        (directory / name).write_text(json.dumps(content, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
