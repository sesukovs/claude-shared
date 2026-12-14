"""Shared Claude helpers used by the year-planner and wishlist apps."""

from claude_shared.client import FAST_MODEL, SMART_MODEL, get_client
from claude_shared.dynamo import from_dynamo, to_dynamo
from claude_shared.jobs import Job, JobStatus, JobStore
from claude_shared.research import ResearchResult, Source, research
from claude_shared.structured import StructuredOutputError, extract

__version__ = "0.1.0"

__all__ = [
    "FAST_MODEL",
    "SMART_MODEL",
    "Job",
    "JobStatus",
    "JobStore",
    "ResearchResult",
    "Source",
    "StructuredOutputError",
    "extract",
    "from_dynamo",
    "get_client",
    "research",
    "to_dynamo",
]
