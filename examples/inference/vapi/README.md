# Vapi with Moss Inference as the LLM

Points a [Vapi](https://vapi.ai) assistant at Moss Inference through Vapi's `custom-llm` provider. Vapi handles speech, Moss Inference generates each reply, and the `X-Moss-Indexes` header makes the gateway search your index on every turn. No webhook server is needed. (In [`apps/vapi-moss`](../../../apps/vapi-moss), by contrast, Vapi's own LLM calls Moss search as a tool through a webhook you host.)

- `assistant.json` is the assistant config.
- `simulate_vapi_request.py` sends the gateway a streaming request shaped like the one Vapi sends and checks the answer.

Needs `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` ([setup](../README.md#prerequisites)), the demo index (`uv run seed.py` in [grounded-answer](../grounded-answer)), [uv](https://docs.astral.sh/uv/), and a Vapi private API key in `VAPI_API_KEY` for steps 2 to 5.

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

Vapi does not take `Authorization` from `model.headers`. It sends the API key of a Custom LLM credential as `Authorization: Bearer <apiKey>`, so the key is `<project_id>:<project_key>` with no prefix. In the Vapi dashboard: Integrations, Custom LLM, paste it. Or with the API:

```bash
curl --fail-with-body -sS https://api.vapi.ai/credential \
  -H "Authorization: Bearer $VAPI_API_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"provider\": \"custom-llm\", \"name\": \"moss-inference\", \"apiKey\": \"$MOSS_PROJECT_ID:$MOSS_PROJECT_KEY\"}"
```

```text
{"id":"<credential id>","orgId":"<org id>","provider":"custom-llm","createdAt":"...","updatedAt":"...","name":"moss-inference"}
```

## 3. Create the assistant

```bash
curl --fail-with-body -sS https://api.vapi.ai/assistant \
  -H "Authorization: Bearer $VAPI_API_KEY" \
  -H "Content-Type: application/json" \
  -d @assistant.json
```

Note the `id` in the response. If your Vapi org has more than one Custom LLM credential, add a top-level `"credentialIds": ["<credential id from step 2>"]` to `assistant.json` (next to `model`, not inside it).

## 4. Test

Open the assistant in the Vapi dashboard, press Talk and ask "How long does delivery to Canada take?". Then print the transcript of that call:

```bash
curl --fail-with-body -sS "https://api.vapi.ai/call?assistantId=<assistant id>&limit=1" \
  -H "Authorization: Bearer $VAPI_API_KEY" \
  | jq -r '.[0].messages[] | select(.role != "system") | "\(.role): \(.message)"'
```

```text
bot: Hi. This is Acme support. Can I help?
user: How long does delivery to Canada take?
bot: Standard delivery to Canada takes 5 to 7 business days.
```

To test without audio, use Vapi's Chat API. It needs a payment method on the Vapi account; without one it returns `402 payment_method_missing`.

```bash
curl --fail-with-body -sS https://api.vapi.ai/chat \
  -H "Authorization: Bearer $VAPI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"assistantId": "<assistant id>", "input": "How long does delivery to Canada take?"}'
```

## 5. Clean up

```bash
curl --fail-with-body -sS -X DELETE https://api.vapi.ai/assistant/<assistant id> -H "Authorization: Bearer $VAPI_API_KEY"
curl --fail-with-body -sS -X DELETE https://api.vapi.ai/credential/<credential id> -H "Authorization: Bearer $VAPI_API_KEY"
```
