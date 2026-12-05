"""HaryAI chat models."""

from __future__ import annotations

import json
from typing import Any

import openai
from langchain_core.language_models import LangSmithParams, LanguageModelInput
from langchain_core.messages import AIMessage, AIMessageChunk
from langchain_core.outputs import ChatGenerationChunk, ChatResult
from langchain_core.utils import from_env, secret_from_env
from langchain_openai.chat_models.base import BaseChatOpenAI
from pydantic import ConfigDict, Field, SecretStr, model_validator
from typing_extensions import Self

from langchain_haryai._models import API_KEY_ENV, BASE_URL, DEFAULT_MODEL

BASE_URL_ENV = "HARYAI_API_BASE"


def _reasoning_from_message(message: AIMessage) -> str | None:
    """Return the reasoning text stored on an assistant message, if any."""
    reasoning = message.additional_kwargs.get("reasoning_content")
    if isinstance(reasoning, str) and reasoning:
        return reasoning
    return None


class ChatHaryAI(BaseChatOpenAI):
    """Chat models on HaryAI, an OpenAI-compatible API.

    HaryAI serves chat models at a discount off their official prices. The
    model ids are the vendors' own; `langchain_haryai.MODELS` lists them as
    of this release, and https://haryai.com/models.json has the current list.

    Setup:
        Install `langchain-haryai` and set `HARYAI_API_KEY`. Sign up at
        https://haryai.com and copy a key from the account page.

        ```bash
        pip install -U langchain-haryai
        export HARYAI_API_KEY="your-api-key"
        ```

    Key init args (completion params):
        model:
            HaryAI model id. Defaults to the first id in `MODELS`.
        temperature:
            Sampling temperature.
        max_tokens:
            Max number of tokens to generate, reasoning included.
        reasoning_effort:
            Reasoning level, for example `"low"` or `"high"`.

    Key init args (client params):
        api_key:
            HaryAI API key. Read from `HARYAI_API_KEY` if not passed.
        base_url:
            API base URL. Read from `HARYAI_API_BASE`, defaults to
            `langchain_haryai.BASE_URL`.
        timeout:
            Timeout for requests.
        max_retries:
            Max number of retries.

    Instantiate:
        ```python
        from langchain_haryai import MODELS, ChatHaryAI

        model = ChatHaryAI()  # or ChatHaryAI(model=MODELS[1]["id"])
        ```

    Invoke:
        ```python
        model.invoke("Explain prompt caching in one sentence.")
        ```

    Stream:
        ```python
        for chunk in model.stream("Write a haiku about rain."):
            print(chunk.text, end="")
        ```

    Tool calling and structured output work as with `ChatOpenAI`
    (`bind_tools`, `with_structured_output`).

    Reasoning:
        The models think before they answer. The reasoning text is in
        `message.additional_kwargs["reasoning_content"]`, in `invoke` and in
        `stream`. `ChatHaryAI` sends it back on assistant messages, which
        some models need in a tool calling loop.

    `ChatHaryAI` uses the `/v1/chat/completions` endpoint.
    """

    model_name: str = Field(default=DEFAULT_MODEL, alias="model")
    """HaryAI model id."""
    api_key: SecretStr | None = Field(
        default_factory=secret_from_env(API_KEY_ENV, default=None),
    )
    """HaryAI API key. Read from `HARYAI_API_KEY` if not provided."""
    api_base: str = Field(
        alias="base_url",
        default_factory=from_env(BASE_URL_ENV, default=BASE_URL),
    )
    """HaryAI API base URL. Read from `HARYAI_API_BASE` if not provided."""
    stream_usage: bool | None = True
    """Include token usage in streamed responses."""

    model_config = ConfigDict(populate_by_name=True)

    @property
    def _llm_type(self) -> str:
        """Return type of chat model."""
        return "chat-haryai"

    @property
    def lc_secrets(self) -> dict[str, str]:
        """A map of constructor argument names to secret ids."""
        return {"api_key": API_KEY_ENV}

    def _get_ls_params(
        self,
        stop: list[str] | None = None,
        **kwargs: Any,
    ) -> LangSmithParams:
        ls_params = super()._get_ls_params(stop=stop, **kwargs)
        ls_params["ls_provider"] = "haryai"
        return ls_params

    @model_validator(mode="after")
    def validate_environment(self) -> Self:
        """Check the API key and build OpenAI clients pointed at HaryAI."""
        if self.api_base == BASE_URL and not (
            self.api_key and self.api_key.get_secret_value()
        ):
            msg = (
                f"{API_KEY_ENV} must be set, or pass api_key=... "
                "Copy a key from your account page at https://haryai.com."
            )
            raise ValueError(msg)
        client_params: dict = {
            k: v
            for k, v in {
                "api_key": self.api_key.get_secret_value() if self.api_key else None,
                "base_url": self.api_base,
                "timeout": self.request_timeout,
                "max_retries": self.max_retries,
                "default_headers": self.default_headers,
                "default_query": self.default_query,
            }.items()
            if v is not None
        }
        if not (self.client or None):
            sync_specific: dict = {"http_client": self.http_client}
            self.root_client = openai.OpenAI(**client_params, **sync_specific)
            self.client = self.root_client.chat.completions
        if not (self.async_client or None):
            async_specific: dict = {"http_client": self.http_async_client}
            self.root_async_client = openai.AsyncOpenAI(
                **client_params, **async_specific
            )
            self.async_client = self.root_async_client.chat.completions
        return self

    def _use_responses_api(self, payload: dict) -> bool:
        # Every model on HaryAI answers /v1/chat/completions.
        return False

    def _get_request_payload(
        self,
        input_: LanguageModelInput,
        *,
        stop: list[str] | None = None,
        **kwargs: Any,
    ) -> dict:
        messages = self._convert_input(input_).to_messages()
        payload = super()._get_request_payload(input_, stop=stop, **kwargs)
        payload.pop("store", None)
        for message, message_dict in zip(
            messages, payload.get("messages", []), strict=False
        ):
            role = message_dict.get("role")
            if role == "developer":
                message_dict["role"] = "system"
            elif role == "tool" and isinstance(message_dict.get("content"), list):
                message_dict["content"] = json.dumps(message_dict["content"])
            elif role == "assistant" and isinstance(message, AIMessage):
                if isinstance(message_dict.get("content"), list):
                    message_dict["content"] = "".join(
                        block.get("text", "")
                        for block in message_dict["content"]
                        if isinstance(block, dict) and block.get("type") == "text"
                    )
                reasoning = _reasoning_from_message(message)
                if reasoning:
                    message_dict["reasoning_content"] = reasoning
        return payload

    def _create_chat_result(
        self,
        response: dict | openai.BaseModel,
        generation_info: dict | None = None,
    ) -> ChatResult:
        result = super()._create_chat_result(response, generation_info)
        response_dict = (
            response
            if isinstance(response, dict)
            else response.model_dump(
                exclude={"choices": {"__all__": {"message": {"parsed"}}}},
                warnings=False,
            )
        )
        choices = response_dict.get("choices") or []
        for generation, choice in zip(result.generations, choices, strict=False):
            generation.message.response_metadata["model_provider"] = "haryai"
            reasoning = (choice.get("message") or {}).get("reasoning_content")
            if isinstance(reasoning, str) and reasoning:
                generation.message.additional_kwargs["reasoning_content"] = reasoning
        return result

    def _convert_chunk_to_generation_chunk(
        self,
        chunk: dict,
        default_chunk_class: type,
        base_generation_info: dict | None,
    ) -> ChatGenerationChunk | None:
        generation_chunk = super()._convert_chunk_to_generation_chunk(
            chunk, default_chunk_class, base_generation_info
        )
        if not generation_chunk or not isinstance(
            generation_chunk.message, AIMessageChunk
        ):
            return generation_chunk
        if choices := chunk.get("choices"):
            generation_chunk.message.response_metadata = {
                **generation_chunk.message.response_metadata,
                "model_provider": "haryai",
            }
            reasoning = (choices[0].get("delta") or {}).get("reasoning_content")
            if isinstance(reasoning, str) and reasoning:
                generation_chunk.message.additional_kwargs["reasoning_content"] = (
                    reasoning
                )
        return generation_chunk
