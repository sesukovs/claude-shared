"""Async jobs in DynamoDB.

API Gateway gives an integration about 30 seconds; agent calls with web search
can take longer. The API Lambda creates a job and invokes the worker Lambda
asynchronously; the frontend polls the job.
"""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

import boto3

from claude_shared.dynamo import from_dynamo, to_dynamo

JOB_TTL_SECONDS = 7 * 24 * 3600


class JobStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"


@dataclass
class Job:
    id: str
    owner: str
    kind: str
    status: JobStatus
    payload: dict[str, Any]
    result: dict[str, Any] | None = None
    error: str | None = None
    created_at: int = 0
    updated_at: int = 0

    def to_public(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "kind": self.kind,
            "status": str(self.status),
            "result": self.result,
            "error": self.error,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


class JobStore:
    """Jobs live in the app's single table under pk=USER#<owner>, sk=JOB#<id>."""

    def __init__(self, table_name: str, dynamodb: Any = None) -> None:
        self.table = (dynamodb or boto3.resource("dynamodb")).Table(table_name)

    def create(self, owner: str, kind: str, payload: dict[str, Any]) -> Job:
        now = int(time.time())
        job = Job(
            id=uuid.uuid4().hex,
            owner=owner,
            kind=kind,
            status=JobStatus.PENDING,
            payload=payload,
            created_at=now,
            updated_at=now,
        )
        self.table.put_item(
            Item={
                "pk": f"USER#{owner}",
                "sk": f"JOB#{job.id}",
                "type": "job",
                "kind": kind,
                "status": str(job.status),
                "payload": to_dynamo(payload),
                "created_at": now,
                "updated_at": now,
                "ttl": now + JOB_TTL_SECONDS,
            }
        )
        return job

    def get(self, owner: str, job_id: str) -> Job | None:
        item = self.table.get_item(Key={"pk": f"USER#{owner}", "sk": f"JOB#{job_id}"}).get("Item")
        if not item:
            return None
        return Job(
            id=job_id,
            owner=owner,
            kind=item["kind"],
            status=JobStatus(item["status"]),
            payload=from_dynamo(item.get("payload", {})),
            result=from_dynamo(item.get("result")),
            error=item.get("error"),
            created_at=int(item["created_at"]),
            updated_at=int(item["updated_at"]),
        )

    def set_status(
        self,
        owner: str,
        job_id: str,
        status: JobStatus,
        *,
        result: dict[str, Any] | None = None,
        error: str | None = None,
    ) -> None:
        expr = "SET #s = :s, updated_at = :u"
        values: dict[str, Any] = {":s": str(status), ":u": int(time.time())}
        if result is not None:
            expr += ", #r = :r"
            values[":r"] = to_dynamo(result)
        if error is not None:
            expr += ", #e = :e"
            values[":e"] = error[:2000]
        names = {"#s": "status"}
        if result is not None:
            names["#r"] = "result"
        if error is not None:
            names["#e"] = "error"
        self.table.update_item(
            Key={"pk": f"USER#{owner}", "sk": f"JOB#{job_id}"},
            UpdateExpression=expr,
            ExpressionAttributeNames=names,
            ExpressionAttributeValues=values,
        )
