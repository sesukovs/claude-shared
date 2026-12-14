"""Web research with Claude's server-side web search tool, keeping sources."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

from claude_shared.client import SMART_MODEL

log = logging.getLogger(__name__)

# Basic web search tool version; newer versions add dynamic filtering.
WEB_SEARCH_TOOL_TYPE = "web_search_20250305"
MAX_CONTINUATIONS = 5


@dataclass(frozen=True)
class Source:
    url: str
    title: str


@dataclass
class ResearchResult:
    text: str
    sources: list[Source] = field(default_factory=list)


def research(
    client: Any,
    *,
    system: str,
    prompt: str,
    model: str | None = None,
    max_searches: int = 5,
    max_tokens: int = 8192,
    allowed_domains: list[str] | None = None,
    user_location: dict[str, str] | None = None,
) -> ResearchResult:
    """Let Claude search the web and answer in prose; return the text and cited sources.

    Handles ``pause_turn`` by sending the paused assistant turn back unchanged.
    Turn the answer into data with :func:`claude_shared.structured.extract` afterwards.
    """
    tool: dict[str, Any] = {
        "type": WEB_SEARCH_TOOL_TYPE,
        "name": "web_search",
        "max_uses": max_searches,
    }
    if allowed_domains:
        tool["allowed_domains"] = allowed_domains
    if user_location:
        tool["user_location"] = {"type": "approximate", **user_location}

    messages: list[dict[str, Any]] = [{"role": "user", "content": prompt}]
    content: list[Any] = []
    for _ in range(MAX_CONTINUATIONS):
        response = client.messages.create(
            model=model or SMART_MODEL,
            max_tokens=max_tokens,
            system=system,
            messages=messages,
            tools=[tool],
        )
        content.extend(response.content)
        if response.stop_reason != "pause_turn":
            break
        messages = [*messages, {"role": "assistant", "content": response.content}]
    else:
        log.warning("research stopped after %d continuations", MAX_CONTINUATIONS)

    return _collect(content)


def _collect(content: list[Any]) -> ResearchResult:
    parts: list[str] = []
    sources: dict[str, Source] = {}
    for block in content:
        if getattr(block, "type", None) != "text":
            continue
        parts.append(block.text)
        for c in getattr(block, "citations", None) or []:
            url = getattr(c, "url", None)
            if url and url not in sources:
                sources[url] = Source(url=url, title=getattr(c, "title", "") or url)
    return ResearchResult(text="".join(parts).strip(), sources=list(sources.values()))
