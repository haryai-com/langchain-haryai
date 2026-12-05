"""Unit tests for ChatHaryAI's own behaviour."""

import pytest
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from langchain_haryai import BASE_URL, MODELS, ChatHaryAI


def test_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HARYAI_API_KEY", "k")
    monkeypatch.delenv("HARYAI_API_BASE", raising=False)
    model = ChatHaryAI()
    assert model.model_name == MODELS[0]["id"]
    assert model.api_base == BASE_URL
    assert model._llm_type == "chat-haryai"
    assert model._get_ls_params()["ls_provider"] == "haryai"


def test_missing_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("HARYAI_API_KEY", raising=False)
    monkeypatch.delenv("HARYAI_API_BASE", raising=False)
    with pytest.raises(ValueError, match="HARYAI_API_KEY"):
        ChatHaryAI()


def test_reasoning_sent_back() -> None:
    model = ChatHaryAI(api_key="k")
    ai = AIMessage(
        content="",
        additional_kwargs={"reasoning_content": "Look up the weather."},
        tool_calls=[{"name": "weather", "args": {"city": "Tokyo"}, "id": "c1"}],
    )
    payload = model._get_request_payload(
        [
            HumanMessage("Weather in Tokyo?"),
            ai,
            ToolMessage(content=[{"type": "text", "text": "sunny"}], tool_call_id="c1"),
        ]
    )
    assistant = payload["messages"][1]
    assert assistant["reasoning_content"] == "Look up the weather."
    assert isinstance(payload["messages"][2]["content"], str)
    assert "store" not in payload


def test_reasoning_read_from_response() -> None:
    model = ChatHaryAI(api_key="k")
    result = model._create_chat_result(
        {
            "model": MODELS[0]["id"],
            "choices": [
                {
                    "index": 0,
                    "finish_reason": "stop",
                    "message": {
                        "role": "assistant",
                        "content": "Hi.",
                        "reasoning_content": "Say hi.",
                    },
                }
            ],
        }
    )
    message = result.generations[0].message
    assert message.additional_kwargs["reasoning_content"] == "Say hi."
    assert message.response_metadata["model_provider"] == "haryai"
