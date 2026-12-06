# Use Moss Inference in Vapi

[Vapi](https://vapi.ai) handles the speech and calls Moss Inference as a Custom LLM. You need your Moss project id and key ([setup](../README.md#prerequisites)). There is no server to host.

## Set it up in the dashboard

1. **Integrations > Model Providers > Custom LLM**: paste `<project_id>:<project_key>` into **API Key**, leave the OAuth2 fields empty, and press **Save**.
2. **Assistants**: open your assistant and click the **Model** card. In **Model Settings**, set:
   - **Model** (the dropdown): `Custom LLM`
   - **Model** (the text field): `moss/fastlane-1`
   - **Custom LLM URL**: `https://inference.moss.dev/v1`
3. Press **Publish > Next > Publish**, then **Talk**.

<img src="custom-llm.png" width="400" alt="Vapi Model Settings panel with Custom LLM selected, model moss/fastlane-1 and Custom LLM URL https://inference.moss.dev/v1">

## Answer from your own data

Moss searches your index on every turn when the request has an `X-Moss-Indexes` header. Model Settings has no field for headers, so set it through the API. This needs [jq](https://jqlang.org), a Vapi private API key in `VAPI_API_KEY`, the assistant's id in `ASSISTANT_ID`, and an index. For the demo index used here, run `uv run seed.py` in [grounded-answer](../grounded-answer).

```bash
curl --fail-with-body -sS "https://api.vapi.ai/assistant/$ASSISTANT_ID" -H "Authorization: Bearer $VAPI_API_KEY" \
  | jq '{model: (.model + {headers: {"X-Moss-Indexes": "moss-inference-demo-faq"}})}' \
  | curl --fail-with-body -sS -X PATCH "https://api.vapi.ai/assistant/$ASSISTANT_ID" \
      -H "Authorization: Bearer $VAPI_API_KEY" -H "Content-Type: application/json" -d @-
```

It reads the model first because `PATCH` replaces the whole `model` object, including the system prompt. The header stays when you later publish from the dashboard. Reload the assistant page, press **Talk** and ask "How long does delivery to Canada take?". The demo index says 5-7 business days.

## Set it up with the API instead

[`assistant.json`](assistant.json) is a complete assistant, header included. With `VAPI_API_KEY` set and the demo index seeded (see above), store the Moss key, then create the assistant. Skip the first command if you already saved the key in the dashboard:

```bash
curl --fail-with-body -sS https://api.vapi.ai/credential -H "Authorization: Bearer $VAPI_API_KEY" -H "Content-Type: application/json" \
  -d "{\"provider\": \"custom-llm\", \"name\": \"moss-inference\", \"apiKey\": \"$MOSS_PROJECT_ID:$MOSS_PROJECT_KEY\"}"
curl --fail-with-body -sS https://api.vapi.ai/assistant -H "Authorization: Bearer $VAPI_API_KEY" -H "Content-Type: application/json" -d @assistant.json
```

To check your Moss key and the demo index without Vapi, `uv run simulate_vapi_request.py` sends the gateway a Vapi-shaped request. It ends with `PASS` and the answer about Canada.
