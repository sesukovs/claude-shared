"""Minimal stand-ins for Anthropic SDK response objects."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any


def usage() -> SimpleNamespace:
    return SimpleNamespace(input_tokens=10, output_tokens=5)


def tool_use(name: str, payload: dict[str, Any]) -> SimpleNamespace:
    return SimpleNamespace(type="tool_use", name=name, input=payload)


def text(value: str, citations: list[tuple[str, str]] | None = None) -> SimpleNamespace:
    cites = [SimpleNamespace(url=u, title=t) for u, t in (citations or [])]
    return SimpleNamespace(type="text", text=value, citations=cites)


def response(content: list[Any], stop_reason: str = "end_turn") -> SimpleNamespace:
    return SimpleNamespace(content=content, stop_reason=stop_reason, model="fake", usage=usage())


class FakeClient:
    """Returns queued responses and records every request."""

    def __init__(self, *responses: SimpleNamespace) -> None:
        self._responses = list(responses)
        self.calls: list[dict[str, Any]] = []
        self.messages = self

    def create(self, **kwargs: Any) -> SimpleNamespace:
        self.calls.append(kwargs)
        return self._responses.pop(0)
