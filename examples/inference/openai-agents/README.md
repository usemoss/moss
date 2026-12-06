# OpenAI Agents SDK

Uses Moss Inference as the model in the [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/). `main.py` streams two answers from one agent: one grounded in the demo index, named in the `X-Moss-Indexes` header, and one that calls a local function tool. The agent uses `OpenAIResponsesModel`, so requests go to `/v1/responses`. No OpenAI key is needed.

Needs `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` ([setup](../README.md#prerequisites)), the demo index (`uv run seed.py` in [grounded-answer](../grounded-answer)) and [uv](https://docs.astral.sh/uv/).

```bash
uv run main.py
```

```text
Q: How long does delivery to Canada take?
A: Standard delivery to Canada takes 5–7 business days.

Q: Where is my order A1001?
[tool call] lookup_order({"order_id": "A1001"})
[tool result] {'order_id': 'A1001', 'status': 'shipped', 'carrier': 'UPS', 'eta': '2026-01-15'}
A: Your order A1001 has shipped via UPS, with an estimated delivery date of January 15, 2026.
```

The wording varies. Checked with `openai-agents` 0.26.2:

- `OpenAIChatCompletionsModel` with the same client also works, through `/v1/chat/completions`.
- OpenAI hosted tools are not available. Adding `WebSearchTool()` returns `400 - tools[1] of type web_search is not supported`.
- `set_tracing_disabled(True)` stops the SDK from trying to export traces to OpenAI.
