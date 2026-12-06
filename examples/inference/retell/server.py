# /// script
# requires-python = ">=3.11"
# dependencies = ["fastapi>=0.115", "uvicorn[standard]>=0.30", "openai>=1.66"]
# ///
import asyncio
import hmac
import os
import sys

import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from openai import AsyncOpenAI, OpenAIError

INDEX = "moss-inference-demo-faq"
BEGIN_MESSAGE = "Hi, this is Acme support. How can I help?"
SYSTEM_PROMPT = (
    "You are the phone support agent for Acme. Answer only from the facts provided, "
    "in one or two short spoken sentences. If they do not contain the answer, "
    "say you don't have that information."
)
REMINDER = "(The caller has been silent for a while. Check in with them briefly.)"

project_id = os.environ.get("MOSS_PROJECT_ID")
project_key = os.environ.get("MOSS_PROJECT_KEY")
if not project_id or not project_key:
    sys.exit("Set MOSS_PROJECT_ID and MOSS_PROJECT_KEY")
path_secret = os.environ.get("RETELL_PATH_SECRET")
if not path_secret:
    sys.exit("Set RETELL_PATH_SECRET (generate one with: openssl rand -hex 16)")

client = AsyncOpenAI(
    base_url="https://inference.moss.dev/v1",
    api_key=f"{project_id}:{project_key}",
    default_headers={"X-Moss-Indexes": INDEX},
)
app = FastAPI()


def to_messages(event):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for utterance in event["transcript"]:
        role = "assistant" if utterance["role"] == "agent" else "user"
        messages.append({"role": role, "content": utterance["content"]})
    if event["interaction_type"] == "reminder_required":
        messages.append({"role": "user", "content": REMINDER})
    return messages


async def respond(websocket, event):
    response_id = event["response_id"]

    async def send(content, complete):
        await websocket.send_json(
            {
                "response_type": "response",
                "response_id": response_id,
                "content": content,
                "content_complete": complete,
            }
        )

    try:
        stream = await client.chat.completions.create(
            model="moss/fastlane-1", messages=to_messages(event), stream=True
        )
        async with stream:
            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    await send(chunk.choices[0].delta.content, False)
        await send("", True)
    except OpenAIError as error:
        print(f"Moss Inference request failed: {error}", file=sys.stderr)
        await send("Sorry, I'm having trouble right now.", True)


@app.websocket("/{secret}/llm-websocket/{call_id}")
async def llm_websocket(websocket: WebSocket, secret: str, call_id: str):
    if not hmac.compare_digest(secret.encode(), path_secret.encode()):
        await websocket.close()
        return
    await websocket.accept()
    print(f"Call connected: {call_id}", flush=True)
    await websocket.send_json({"response_type": "config", "config": {"auto_reconnect": True}})
    await websocket.send_json(
        {
            "response_type": "response",
            "response_id": 0,
            "content": BEGIN_MESSAGE,
            "content_complete": True,
        }
    )
    in_flight = None
    try:
        async for event in websocket.iter_json():
            kind = event.get("interaction_type")
            if kind == "ping_pong":
                await websocket.send_json({"response_type": "ping_pong", "timestamp": event["timestamp"]})
            elif kind in ("response_required", "reminder_required"):
                if in_flight:
                    in_flight.cancel()
                in_flight = asyncio.create_task(respond(websocket, event))
    except WebSocketDisconnect:
        pass
    finally:
        if in_flight:
            in_flight.cancel()


if __name__ == "__main__":
    print("Starting on port 8080", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=8080, log_level="warning")
