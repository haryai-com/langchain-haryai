"""Standard LangChain unit tests for ChatHaryAI."""

from langchain_core.language_models import BaseChatModel
from langchain_tests.unit_tests import ChatModelUnitTests

from langchain_haryai import MODELS, ChatHaryAI


class TestChatHaryAIUnit(ChatModelUnitTests):
    @property
    def chat_model_class(self) -> type[BaseChatModel]:
        return ChatHaryAI

    @property
    def chat_model_params(self) -> dict:
        return {"model": MODELS[0]["id"], "api_key": "test-key"}

    @property
    def init_from_env_params(self) -> tuple[dict, dict, dict]:
        return (
            {
                "HARYAI_API_KEY": "api_key",
                "HARYAI_API_BASE": "https://base.example.com/v1",
            },
            {"model": MODELS[0]["id"]},
            {
                "api_key": "api_key",
                "api_base": "https://base.example.com/v1",
            },
        )
