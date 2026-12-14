import boto3
from moto import mock_aws

from claude_shared import config


def test_env_key_wins(monkeypatch):
    config.get_api_key.cache_clear()
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-env")
    assert config.get_api_key() == "sk-env"


def test_reads_key_from_ssm(monkeypatch):
    config.get_api_key.cache_clear()
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("AWS_DEFAULT_REGION", "eu-west-1")
    monkeypatch.setenv(config.API_KEY_PARAM_ENV, "/apps/anthropic-api-key")
    with mock_aws():
        boto3.client("ssm").put_parameter(
            Name="/apps/anthropic-api-key", Value="sk-ssm", Type="SecureString"
        )
        assert config.get_api_key() == "sk-ssm"
    config.get_api_key.cache_clear()
