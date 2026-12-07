# /// script
# requires-python = ">=3.11"
# dependencies = ["websockets>=13"]
# ///
import asyncio
import json
import os
import sys

import websockets

secret = os.environ.get("RETELL_PATH_SECRET")
if not secret:
    sys.exit("Set RETELL_PATH_SECRET to the value the server uses")

URL = "ws://localhost:8080/{}/llm-websocket/test-call"
GREETING = {"role": "agent", "content": "Hi, this is Acme support. How can I help?"}
RETURNS = [GREETING, {"role": "user", "content": "What is your returns policy?"}]
CANADA = RETURNS + [{"role": "user", "content": "Sorry, I meant: how long does delivery to Canada take?"}]


async def main():
    try:
        async with websockets.connect(URL.format("wrong-secret")):
            sys.exit("FAIL: the server accepted a wrong secret")
    except websockets.InvalidStatus as error:
        print("Wrong secret rejected: HTTP", error.response.status_code)

    async with websockets.connect(URL.format(secret)) as ws:
        async def send(event):
            await ws.send(json.dumps(event))

        async def receive():
            event = json.loads(await asyncio.wait_for(ws.recv(), 30))
            print("<-", json.dumps(event, ensure_ascii=False))
            return event

        await receive()
        await receive()

        await send({"interaction_type": "ping_pong", "timestamp": 1703302407333})
        await receive()

        await send({"interaction_type": "update_only", "transcript": RETURNS, "turntaking": "user_turn"})
        await send({"interaction_type": "response_required", "response_id": 1, "transcript": RETURNS})
        await receive()
        await send({"interaction_type": "response_required", "response_id": 2, "transcript": CANADA})

        answer, superseded_completed = "", False
        while True:
            event = await receive()
            if event["response_id"] == 1:
                superseded_completed |= event["content_complete"]
                continue
            answer += event["content"]
            if event["content_complete"]:
                break

    print("\nAnswer to response_id 2:", answer)
    if superseded_completed or "5" not in answer or "7" not in answer:
        sys.exit("FAIL")
    print("PASS: response 1 was dropped after the interruption, response 2 is grounded")


asyncio.run(main())
