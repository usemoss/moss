# Vapi with Moss Inference as the LLM

Points a [Vapi](https://vapi.ai) assistant at Moss Inference through Vapi's `custom-llm` provider. Vapi handles speech, Moss Inference generates each reply, and the `X-Moss-Indexes` header makes the gateway search your index on every turn. No webhook server is needed. (In [`apps/vapi-moss`](../../../apps/vapi-moss), by contrast, Vapi's own LLM calls Moss search as a tool through a webhook you host.)

- `assistant.json` is the assistant config.
- `simulate_vapi_request.py` sends the gateway a streaming request shaped like the one Vapi sends and checks the answer.

Only step 1 was run. Steps 2 to 4 follow Vapi's docs as of December 2026 and were not run against a Vapi account.

Needs `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` ([setup](../README.md#prerequisites)), the demo index (`uv run seed.py` in [grounded-answer](../grounded-answer)), [uv](https://docs.astral.sh/uv/), and a Vapi private API key in `VAPI_API_KEY` for steps 2 to 4.

## 1. Check the gateway with a Vapi-shaped request

```bash
uv run simulate_vapi_request.py
```

```text
Status: 200 text/event-stream; charset=utf-8
Answer: Standard delivery to Canada takes 5 to 7 business days.
PASS: gateway accepted the Vapi-shaped request and streamed a grounded answer
```

Vapi calls `{url}/chat/completions` with `stream: true` and adds `call`, `phoneNumber`, `customer` and `metadata` objects to the body unless `metadataSendMode` is `off`. The script sends them and the gateway ignores them.

## 2. Store the Moss key as a Vapi credential

Vapi does not take `Authorization` from `model.headers`. It sends the API key of a Custom LLM credential as the bearer token. In the Vapi dashboard: Integrations, Custom LLM, paste `<project_id>:<project_key>`. Or with the API:

```bash
curl --fail-with-body -sS https://api.vapi.ai/credential \
  -H "Authorization: Bearer $VAPI_API_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"provider\": \"custom-llm\", \"name\": \"moss-inference\", \"apiKey\": \"$MOSS_PROJECT_ID:$MOSS_PROJECT_KEY\"}"
```

## 3. Create the assistant

```bash
curl --fail-with-body -sS https://api.vapi.ai/assistant \
  -H "Authorization: Bearer $VAPI_API_KEY" \
  -H "Content-Type: application/json" \
  -d @assistant.json
```

Note the `id` in the response. If your Vapi org has more than one Custom LLM credential, add `"credentialIds": ["<credential id from step 2>"]` to `assistant.json`.

## 4. Test

```bash
curl --fail-with-body -sS https://api.vapi.ai/chat \
  -H "Authorization: Bearer $VAPI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"assistantId": "<assistant id>", "input": "How long does delivery to Canada take?"}'
```

The reply in `output` should say 5 to 7 business days. For voice, open the assistant in the Vapi dashboard and press Talk.
