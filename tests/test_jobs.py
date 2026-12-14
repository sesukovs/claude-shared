import boto3
import pytest
from moto import mock_aws

from claude_shared.jobs import JobStatus, JobStore


@pytest.fixture
def store():
    with mock_aws():
        ddb = boto3.resource("dynamodb", region_name="eu-west-1")
        ddb.create_table(
            TableName="t",
            KeySchema=[
                {"AttributeName": "pk", "KeyType": "HASH"},
                {"AttributeName": "sk", "KeyType": "RANGE"},
            ],
            AttributeDefinitions=[
                {"AttributeName": "pk", "AttributeType": "S"},
                {"AttributeName": "sk", "AttributeType": "S"},
            ],
            BillingMode="PAY_PER_REQUEST",
        )
        yield JobStore("t", dynamodb=ddb)


def test_job_lifecycle_with_floats(store):
    job = store.create("u1", "analyze", {"budget": 299.99})
    assert store.get("u1", job.id).status is JobStatus.PENDING

    store.set_status("u1", job.id, JobStatus.DONE, result={"price": 149.5, "n": 2})
    done = store.get("u1", job.id)
    assert done.status is JobStatus.DONE
    assert done.result == {"price": 149.5, "n": 2}
    assert done.payload == {"budget": 299.99}


def test_jobs_are_scoped_by_owner(store):
    job = store.create("u1", "analyze", {})
    assert store.get("u2", job.id) is None
