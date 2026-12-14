"""Runtime configuration. Secrets come from SSM Parameter Store, never from code or CI."""

from __future__ import annotations

import os
from functools import lru_cache

import boto3

# Name of the SSM SecureString parameter holding the Anthropic API key.
API_KEY_PARAM_ENV = "ANTHROPIC_API_KEY_PARAM"


@lru_cache(maxsize=1)
def get_api_key() -> str:
    """Return the Anthropic API key.

    Order: ANTHROPIC_API_KEY env var (local development), then the SSM parameter
    named by ANTHROPIC_API_KEY_PARAM (Lambda). Cached for the life of the
    Lambda execution environment, so SSM is called once per cold start.
    """
    if key := os.environ.get("ANTHROPIC_API_KEY"):
        return key
    param = os.environ.get(API_KEY_PARAM_ENV)
    if not param:
        raise RuntimeError(f"Set ANTHROPIC_API_KEY or {API_KEY_PARAM_ENV}")
    ssm = boto3.client("ssm")
    return ssm.get_parameter(Name=param, WithDecryption=True)["Parameter"]["Value"]
