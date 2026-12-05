"""HaryAI's API address and chat models as of this release.

Generated from HaryAI's site source on 2026-12-05 by haryai-geo/build/
langchain-haryai.mts; don't edit. The current list is at
https://haryai.com/models.json.
"""

BASE_URL = "https://api.haryai.com/v1"
API_KEY_ENV = "HARYAI_API_KEY"

MODELS = [
    {"id": "deepseek-flash", "name": "DeepSeek V4.1 Flash", "image_input": True},
    {"id": "deepseek-v4-pro", "name": "DeepSeek V4 Pro", "image_input": False},
    {"id": "MiniMax-M4", "name": "MiniMax M4", "image_input": True},
]

DEFAULT_MODEL = MODELS[0]["id"]
