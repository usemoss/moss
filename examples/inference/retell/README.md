# Use Moss Inference in Retell AI

Unlike [Vapi](../vapi), [Retell](https://www.retellai.com) does not accept a model URL. Its Custom LLM option connects to a websocket server you host. [`server.py`](server.py) is that server: it sends each caller turn to Moss Inference, which searches your index, and streams the answer back to Retell.

You need `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` ([setup](../README.md#prerequisites)), [uv](https://docs.astral.sh/uv/), and the demo index (`uv run seed.py` in [grounded-answer](../grounded-answer)). To use your own data, change `INDEX`, `BEGIN_MESSAGE` and `SYSTEM_PROMPT` in `server.py`.

## 1. Run the server

```bash
uv run server.py
```

It listens on port 8080. To check it before involving Retell, run the test client in a second terminal. It plays Retell's side of a call, including an interruption:

```bash
uv run test_bridge.py
```

```text
Answer to response_id 2: Standard delivery to Canada takes 5–7 business days.
PASS: response 1 was dropped after the interruption, response 2 is grounded
```

## 2. Expose it

Retell needs a public address. With [cloudflared](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/):

```bash
cloudflared tunnel --url http://localhost:8080
```

It prints an `https://<host>` URL. Keep it and the server running.

**The server does not authenticate callers.** Anyone who finds the URL can spend your Moss credits and query your index. Stop the tunnel when you finish testing, and before real traffic put the server behind a secret path or check the caller.

## 3. Connect it in the Retell dashboard

1. In the [Retell dashboard](https://dashboard.retellai.com), go to **Agents > Create an Agent > Voice Agent**.
2. In the dialog, open **Other options** (top right), choose **Custom LLM** and create the agent.

   <img src="custom-llm.png" width="600" alt="Retell Create agent dialog with the Other options menu open and Custom LLM highlighted">

3. Paste `wss://<host>/llm-websocket` into **Custom LLM URL**. Retell adds the call id to the end of the path.
4. Open **Test > Audio**, press **Run test** and ask "How long does delivery to Canada take?".

You should hear the greeting, then an answer of 5 to 7 business days. The server logs a `WebSocket /llm-websocket/call_...` line when Retell connects.
