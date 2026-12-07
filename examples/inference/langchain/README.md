# LangChain

Uses Moss Inference as the chat model in [LangChain](https://python.langchain.com) through `ChatOpenAI`. `main.py` streams two answers: one grounded in the demo index, named in the `X-Moss-Indexes` header, and one that calls a local function tool.

Needs `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` ([setup](../README.md#prerequisites)), the demo index (`uv run seed.py` in [grounded-answer](../grounded-answer)) and [uv](https://docs.astral.sh/uv/).

```bash
uv run main.py
```

```text
Q: How long does delivery to Canada take?
A: Standard delivery to Canada takes 5–7 business days.

Q: Where is my order A1001?
[tool call] lookup_order({'order_id': 'A1001'})
[tool result] {'order_id': 'A1001', 'status': 'shipped', 'carrier': 'UPS', 'eta': '2026-01-15'}
A: Your order A1001 has shipped via UPS, with an estimated delivery date of January 15, 2026.
```

The wording varies. As written, `ChatOpenAI` calls `/v1/chat/completions`; with `use_responses_api=True` the same script goes to `/v1/responses` and gave the same output. Checked with `langchain-openai` 1.8.7.
