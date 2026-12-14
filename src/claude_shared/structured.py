"""Structured output: force Claude to answer through a tool whose input is a JSON schema."""

from __future__ import annotations

import logging
from typing import Any

from claude_shared.client import FAST_MODEL

log = logging.getLogger(__name__)


class StructuredOutputError(RuntimeError):
    """Claude did not return the expected structured result."""


def extract(
    client: Any,
    *,
    system: str,
    prompt: str,
    schema: dict[str, Any],
    tool_name: str = "submit",
    tool_description: str = "Submit the structured result.",
    model: str | None = None,
    max_tokens: int = 4096,
) -> dict[str, Any]:
    """Return a dict matching ``schema``.

    The model is forced (tool_choice) to call a single tool whose input_schema
    is ``schema``; the tool input is the result. Validation beyond the schema
    (dates in range, enums) stays with the caller.
    """
    response = client.messages.create(
        model=model or FAST_MODEL,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": prompt}],
        tools=[{"name": tool_name, "description": tool_description, "input_schema": schema}],
        tool_choice={"type": "tool", "name": tool_name},
    )
    log.info(
        "structured call model=%s stop=%s in=%s out=%s",
        response.model,
        response.stop_reason,
        response.usage.input_tokens,
        response.usage.output_tokens,
    )
    for block in response.content:
        if block.type == "tool_use" and block.name == tool_name:
            return dict(block.input)
    raise StructuredOutputError(f"No {tool_name!r} tool call (stop_reason={response.stop_reason})")
