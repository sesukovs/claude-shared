import pytest
from fakes import FakeClient, response, text, tool_use

from claude_shared.structured import StructuredOutputError, extract

SCHEMA = {"type": "object", "properties": {"x": {"type": "integer"}}, "required": ["x"]}


def test_extract_forces_tool_and_returns_input():
    client = FakeClient(response([tool_use("submit", {"x": 1})], stop_reason="tool_use"))
    assert extract(client, system="s", prompt="p", schema=SCHEMA) == {"x": 1}
    call = client.calls[0]
    assert call["tool_choice"] == {"type": "tool", "name": "submit"}
    assert call["tools"][0]["input_schema"] == SCHEMA


def test_extract_raises_without_tool_call():
    client = FakeClient(response([text("no tool")]))
    with pytest.raises(StructuredOutputError):
        extract(client, system="s", prompt="p", schema=SCHEMA)
