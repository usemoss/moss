# Retell AI with Moss Inference as the LLM

[Retell AI](https://www.retellai.com) has no OpenAI-compatible LLM setting. Its Custom LLM option opens a websocket to a server you run and exchanges its own events. `server.py` is that server: it turns each Retell `response_required` event into a streaming Moss Inference chat completion with `X-Moss-Indexes`, and streams the text back as Retell `response` events.

- `server.py` is the bridge (FastAPI, one file).
- `test_bridge.py` plays Retell's side of the websocket for one call, so you can check the bridge without a Retell account.

The bridge sends the greeting on connect, echoes `ping_pong`, answers `response_required` and `reminder_required`, and cancels the in-flight request when a newer `response_id` arrives.

Steps 1 and 2 were run against the gateway. Step 3 follows Retell's [LLM WebSocket reference](https://docs.retellai.com/api-references/llm-websocket) as of December 2026 and was not run against a Retell account.

Needs `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` ([setup](../README.md#prerequisites)), the demo index (`uv run seed.py` in [grounded-answer](../grounded-answer)) and [uv](https://docs.astral.sh/uv/).

## 1. Run the bridge

```bash
uv run server.py
```

It listens on port 8080.

## 2. Test it locally

In a second terminal:

```bash
uv run test_bridge.py
```

The client asks about returns as `response_id` 1, then interrupts with a Canada delivery question as `response_id` 2 as soon as the first chunk arrives:

```text
<- {"response_type": "config", "config": {"auto_reconnect": true}}
<- {"response_type": "response", "response_id": 0, "content": "Hi, this is Acme support. How can I help?", "content_complete": true}
<- {"response_type": "ping_pong", "timestamp": 1703302407333}
<- {"response_type": "response", "response_id": 1, "content": "Unused", "content_complete": false}
<- {"response_type": "response", "response_id": 2, "content": "Standard", "content_complete": false}
<- {"response_type": "response", "response_id": 2, "content": " delivery to Canada", "content_complete": false}
<- {"response_type": "response", "response_id": 2, "content": " takes 5", "content_complete": false}
<- {"response_type": "response", "response_id": 2, "content": "–", "content_complete": false}
<- {"response_type": "response", "response_id": 2, "content": "7 business days", "content_complete": false}
<- {"response_type": "response", "response_id": 2, "content": ".", "content_complete": false}
<- {"response_type": "response", "response_id": 2, "content": "", "content_complete": true}

Answer to response_id 2: Standard delivery to Canada takes 5–7 business days.
PASS: response 1 was dropped after the interruption, response 2 is grounded
```

## 3. Connect a Retell agent

Expose the bridge on a public `wss://` URL, for example with a tunnel:

```bash
ngrok http 8080
```

Create an agent whose response engine is your server. Retell appends the call id to the URL, so give it the path without one:

```bash
curl --fail-with-body -sS https://api.retellai.com/create-agent \
  -H "Authorization: Bearer $RETELL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "response_engine": {
      "type": "custom-llm",
      "llm_websocket_url": "wss://<your-tunnel-host>/llm-websocket"
    },
    "voice_id": "retell-Cimo"
  }'
```

In the dashboard the same field is the Custom LLM URL of the agent. Then start a web or phone call with that agent.

The bridge does not authenticate the websocket. Before real traffic, put it behind a secret path or check the caller.
