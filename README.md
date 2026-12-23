# langchain-haryai

LangChain chat model for [HaryAI](https://haryai.com/en?utm_source=github&utm_medium=readme&utm_campaign=langchain-haryai), which sells DeepSeek, MiniMax, Kimi, Anthropic and OpenAI chat models at up to 55% off their official prices. You pay per token, and the model ids are the vendors' own. HaryAI is the model store for builders, AI filmmakers and dreamers, and sells video and image models too.

## Install

```bash
pip install -U langchain-haryai
```

## Get a key

Sign up at [haryai.com](https://haryai.com/en?utm_source=github&utm_medium=readme&utm_campaign=langchain-haryai), then copy a key from your account page and set it:

```bash
export HARYAI_API_KEY="your-api-key"
```

## Use

```python
from langchain_haryai import ChatHaryAI

model = ChatHaryAI(model="deepseek-flash")
print(model.invoke("Explain prompt caching in one sentence.").text)

for chunk in model.stream("Write a haiku about rain."):
    print(chunk.text, end="")
```

Tool calling and structured output work as with `ChatOpenAI`:

```python
from pydantic import BaseModel


class Weather(BaseModel):
    """Get the current weather for a city."""

    city: str


model = ChatHaryAI(model="deepseek-v4-pro").bind_tools([Weather])
print(model.invoke("What's the weather in Tokyo?").tool_calls)
```

The models think before they answer. The reasoning text is in `message.additional_kwargs["reasoning_content"]`, and `ChatHaryAI` sends it back with assistant messages, so a tool calling loop keeps working. `max_tokens` counts reasoning and answer together.

## Models

Prices in US dollars as of 2026-12-23. DeepSeek prices shown are peak rates. V4.1 Flash costs half as much outside Monday to Friday 01:00–04:00 and 06:00–10:00 UTC. The current list and prices are at [haryai.com/models.json](https://haryai.com/models.json) and on the [pricing page](https://haryai.com/en/pricing?utm_source=github&utm_medium=readme&utm_campaign=langchain-haryai).

| Model id | Model | Context | Images in | Input, per 1M tokens | Output, per 1M tokens | Off the official price |
|---|---|---|---|---|---|---|
| `deepseek-flash` | DeepSeek V4.1 Flash | 1M | yes | $0.135 (official $0.3) | $0.54 (official $1.2) | 55% |
| `deepseek-v4-pro` | DeepSeek V4 Pro | 1M | no | $0.594 (official $1.32) | $1.782 (official $3.96) | 55% |
| `MiniMax-M4` | MiniMax M4 | 1M | yes | $0.704 (official $0.8) | $2.728 (official $3.1) | 12% |
| `kimi-k3.1-pro` | Kimi K3.1 Pro | 1M | yes | $1.6 (official $2) | $8 (official $10) | 20% |
| `claude-opus-5-6` | Claude Opus 5.6 | 1M | yes | $3.2 (official $4) | $16 (official $20) | 20% |
| `claude-opus-5-5` | Claude Opus 5.5 | 1M | yes | $3.2 (official $4) | $16 (official $20) | 20% |
| `claude-fable-5-2` | Claude Fable 5.2 | 1M | yes | $6.4 (official $8) | $32 (official $40) | 20% |
| `claude-sonnet-5-6` | Claude Sonnet 5.6 | 1M | yes | $1.6 (official $2) | $8 (official $10) | 20% |
| `claude-sonnet-5-5` | Claude Sonnet 5.5 | 1M | yes | $1.6 (official $2) | $8 (official $10) | 20% |
| `claude-haiku-5-5` | Claude Haiku 5.5 | 1M | yes | $0.08 (official $0.1) | $0.4 (official $0.5) | 20% |
| `gpt-6.2-sol` | GPT-6.2 Sol | 1M | yes | $1.4 (official $2) | $7 (official $10) | 30% |
| `gpt-6.3-astra` | GPT-6.3 Astra | 1M | yes | $5.6 (official $8) | $28 (official $40) | 30% |
| `gpt-6.2-astra` | GPT-6.2 Astra | 1M | yes | $5.6 (official $8) | $28 (official $40) | 30% |
| `gpt-6.1-terra` | GPT-6.1 Terra | 1M | yes | $0.7 (official $1) | $3.5 (official $5) | 30% |
| `gpt-6-luna` | GPT-6 Luna | 1M | yes | $0.07 (official $0.1) | $0.35 (official $0.5) | 30% |

`langchain_haryai.MODELS` has the same ids, as of the installed release.

## Settings

| Argument | Env variable | Default |
|---|---|---|
| `api_key` | `HARYAI_API_KEY` | none |
| `base_url` | `HARYAI_API_BASE` | `https://api.haryai.com/v1` |
| `model` | | `deepseek-flash` |

Other arguments (`temperature`, `max_tokens`, `reasoning_effort`, `timeout`, `max_retries`) are the same as in `ChatOpenAI`. Requests go to `/v1/chat/completions`.

## Links

- [HaryAI API docs](https://haryai.com/en/docs/api?utm_source=github&utm_medium=readme&utm_campaign=langchain-haryai)
- [Pricing](https://haryai.com/en/pricing?utm_source=github&utm_medium=readme&utm_campaign=langchain-haryai)
- Issues: [github.com/haryai-com/langchain-haryai](https://github.com/haryai-com/langchain-haryai/issues)

MIT License. Made by JustOG, Inc., which runs HaryAI.
