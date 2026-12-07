# Use Moss Inference in Retell AI

Build a voice support agent that answers from your FAQ. Unlike [Vapi](../vapi), [Retell](https://www.retellai.com) does not accept a model URL. Its Custom LLM option connects to a websocket server you host. [`server.py`](server.py) is that server: it sends each caller turn to Moss Inference, which searches your index, and streams the answer back to Retell.

You need `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` ([setup](../README.md#prerequisites)), [uv](https://docs.astral.sh/uv/), and the demo index (`uv run seed.py` in [grounded-answer](../grounded-answer)). To use your own data, change `INDEX`, `BEGIN_MESSAGE` and `SYSTEM_PROMPT` in `server.py`.

## 1. Run the server

Retell sends no auth headers, so the server only accepts connections whose path contains a secret. Generate one and start the server:

```bash
export RETELL_PATH_SECRET=$(openssl rand -hex 16)
echo $RETELL_PATH_SECRET
uv run server.py
```

It listens on port 8080. To check it before involving Retell, run the test client in a second terminal with the secret printed above. It tries a wrong secret, then plays Retell's side of a call, including an interruption:

```bash
export RETELL_PATH_SECRET=<secret>
uv run test_bridge.py
```

The output includes:

```text
Wrong secret rejected: HTTP 403
Answer to response_id 2: Standard delivery to Canada takes 5–7 business days.
PASS: response 1 was dropped after the interruption, response 2 is grounded
```

## 2. Expose it

Retell needs a public address. With [cloudflared](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/):

```bash
cloudflared tunnel --url http://localhost:8080
```

It prints an `https://<host>` URL. Keep it and the server running.

Keep the full websocket URL in the next step private: it contains the secret, and anyone who has it can spend your Moss credits and query your index.

## 3. Connect it in the Retell dashboard

1. In the [Retell dashboard](https://dashboard.retellai.com), go to **Agents > Create an Agent > Voice Agent**.
2. In the dialog, open **Other options** (top right) and choose **Custom LLM**. This creates the agent right away.

   <img src="custom-llm.png" width="600" alt="Retell Create agent dialog with the Other options menu open and Custom LLM highlighted">

3. Replace the placeholder in **Custom LLM URL** with `wss://<host>/<secret>/llm-websocket`. It saves automatically, and Retell adds the call id to the end of the path.
4. Open **Test > Audio**, press **Run test** and ask about delivery:

```text
Agent: Hi, this is Acme support. How can I help?
You:   How long does delivery to Canada take?
Agent: Standard delivery to Canada takes 5–7 business days.
```

The server prints `Call connected: call_...` when Retell connects.
