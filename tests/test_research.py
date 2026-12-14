from fakes import FakeClient, response, text

from claude_shared.research import WEB_SEARCH_TOOL_TYPE, research


def test_research_collects_text_and_unique_sources():
    client = FakeClient(
        response(
            [
                text("Marathon is on ", [("https://a.example", "A")]),
                text("7 Dec.", [("https://a.example", "A"), ("https://b.example", "B")]),
            ]
        )
    )
    result = research(client, system="s", prompt="when?", max_searches=3)
    assert result.text == "Marathon is on 7 Dec."
    assert [s.url for s in result.sources] == ["https://a.example", "https://b.example"]
    tool = client.calls[0]["tools"][0]
    assert tool["type"] == WEB_SEARCH_TOOL_TYPE and tool["max_uses"] == 3


def test_research_continues_after_pause_turn():
    paused = [text("Searching... ")]
    client = FakeClient(response(paused, "pause_turn"), response([text("done")]))
    result = research(client, system="s", prompt="q")
    assert result.text == "Searching... done"
    second = client.calls[1]["messages"]
    assert second[-1] == {"role": "assistant", "content": paused}
