"""Live tests against the HaryAI API.

They run only when `HARYAI_API_KEY` is set, on the cheapest chat model with a
small `max_tokens`, so a full run costs a fraction of a cent.
"""

import os

import pytest
from langchain_core.messages import AIMessageChunk, HumanMessage, ToolMessage
from pydantic import BaseModel

from langchain_haryai import MODELS, ChatHaryAI

pytestmark = pytest.mark.skipif(
    not os.environ.get("HARYAI_API_KEY"), reason="HARYAI_API_KEY is not set"
)

MODEL = MODELS[0]["id"]


def _model(**kwargs: object) -> ChatHaryAI:
    return ChatHaryAI(model=MODEL, max_tokens=50, timeout=60, **kwargs)


def test_invoke() -> None:
    message = _model().invoke("Reply with the single word: ok")
    assert message.text.strip()
    assert message.usage_metadata and message.usage_metadata["output_tokens"] > 0
    assert message.response_metadata["model_provider"] == "haryai"


def test_stream() -> None:
    full: AIMessageChunk | None = None
    for chunk in _model().stream("Reply with the single word: ok"):
        full = chunk if full is None else full + chunk
    assert full is not None and full.text.strip()
    assert full.usage_metadata and full.usage_metadata["total_tokens"] > 0


class Weather(BaseModel):
    """Get the current weather for a city."""

    city: str


def test_tool_loop() -> None:
    model = _model().bind_tools([Weather], tool_choice="Weather")
    question = HumanMessage("Weather in Tokyo?")
    call = model.invoke([question])
    assert call.tool_calls and call.tool_calls[0]["args"]["city"]
    answer = _model().invoke(
        [
            question,
            call,
            ToolMessage("Sunny, 20 C", tool_call_id=call.tool_calls[0]["id"]),
        ]
    )
    assert answer.text.strip()
