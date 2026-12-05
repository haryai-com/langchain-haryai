"""LangChain integration for HaryAI."""

from importlib import metadata

from langchain_haryai._models import BASE_URL, MODELS
from langchain_haryai.chat_models import ChatHaryAI

try:
    __version__ = metadata.version(__package__)
except metadata.PackageNotFoundError:
    __version__ = ""

__all__ = ["BASE_URL", "MODELS", "ChatHaryAI", "__version__"]
