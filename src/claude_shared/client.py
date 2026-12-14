"""Anthropic client factory and model choices."""

from __future__ import annotations

import os
from functools import lru_cache

import anthropic

from claude_shared.config import get_api_key

# Cheap model for parsing and extraction, stronger one for analysis and advice.
# Override per environment without a code change.
FAST_MODEL = os.environ.get("CLAUDE_FAST_MODEL", "claude-haiku-5-5")
SMART_MODEL = os.environ.get("CLAUDE_SMART_MODEL", "claude-sonnet-5-5")


@lru_cache(maxsize=1)
def get_client() -> anthropic.Anthropic:
    # A few retries with backoff are built into the SDK; keep them modest
    # because Lambda time is billed.
    return anthropic.Anthropic(api_key=get_api_key(), max_retries=3, timeout=120.0)
