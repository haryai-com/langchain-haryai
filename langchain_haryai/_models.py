"""HaryAI's API address and chat models as of this release.

Generated from HaryAI's site source on 2026-12-23 by haryai-geo/build/
langchain-haryai.mts; don't edit. The current list is at
https://haryai.com/models.json.
"""

BASE_URL = "https://api.haryai.com/v1"
API_KEY_ENV = "HARYAI_API_KEY"

MODELS = [
    {"id": "deepseek-flash", "name": "DeepSeek V4.1 Flash", "image_input": True},
    {"id": "deepseek-v4-pro", "name": "DeepSeek V4 Pro", "image_input": False},
    {"id": "MiniMax-M4", "name": "MiniMax M4", "image_input": True},
    {"id": "kimi-k3.1-pro", "name": "Kimi K3.1 Pro", "image_input": True},
    {"id": "claude-opus-5-6", "name": "Claude Opus 5.6", "image_input": True},
    {"id": "claude-opus-5-5", "name": "Claude Opus 5.5", "image_input": True},
    {"id": "claude-fable-5-2", "name": "Claude Fable 5.2", "image_input": True},
    {"id": "claude-sonnet-5-6", "name": "Claude Sonnet 5.6", "image_input": True},
    {"id": "claude-sonnet-5-5", "name": "Claude Sonnet 5.5", "image_input": True},
    {"id": "claude-haiku-5-5", "name": "Claude Haiku 5.5", "image_input": True},
    {"id": "gpt-6.2-sol", "name": "GPT-6.2 Sol", "image_input": True},
    {"id": "gpt-6.3-astra", "name": "GPT-6.3 Astra", "image_input": True},
    {"id": "gpt-6.2-astra", "name": "GPT-6.2 Astra", "image_input": True},
    {"id": "gpt-6.1-terra", "name": "GPT-6.1 Terra", "image_input": True},
    {"id": "gpt-6-luna", "name": "GPT-6 Luna", "image_input": True},
]

DEFAULT_MODEL = MODELS[0]["id"]
