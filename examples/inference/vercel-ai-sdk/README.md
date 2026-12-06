# Vercel AI SDK

Uses Moss Inference as the model in the [Vercel AI SDK](https://ai-sdk.dev) through `@ai-sdk/openai-compatible`, which talks to `/v1/chat/completions`. `main.mjs` streams two answers with `streamText`: one grounded in the demo index, named in the `X-Moss-Indexes` header, and one that calls a local function tool.

Needs `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` ([setup](../README.md#prerequisites)), the demo index (`uv run seed.py` in [grounded-answer](../grounded-answer)) and Node 22+.

```bash
npm install
node main.mjs
```

```text
Q: How long does delivery to Canada take?
A: Standard delivery to Canada takes 5–7 business days.

Q: Where is my order A1001?
[tool call] lookup_order({"order_id":"A1001"})
[tool result] {"order_id":"A1001","status":"shipped","carrier":"UPS","eta":"2026-01-15"}
A: Your order A1001 has shipped via UPS. The estimated delivery date is January 15, 2026.
```

The wording varies. `stopWhen: isStepCount(3)` allows the step that answers from the tool result. Checked with `ai` 7.1.1 and `@ai-sdk/openai-compatible` 3.0.100.
