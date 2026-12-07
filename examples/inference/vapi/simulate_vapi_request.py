# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx>=0.27"]
# ///
import json
import os
import sys
from pathlib import Path

import httpx

project_id = os.environ.get("MOSS_PROJECT_ID")
project_key = os.environ.get("MOSS_PROJECT_KEY")
if not project_id or not project_key:
    sys.exit("Set MOSS_PROJECT_ID and MOSS_PROJECT_KEY")

model = json.loads((Path(__file__).parent / "assistant.json").read_text())["model"]

VAPI_EXTRAS = {
    "call": {"id": "00000000-0000-4000-8000-000000000001", "type": "inboundPhoneCall", "status": "in-progress"},
    "phoneNumber": {"number": "+15555550199", "provider": "twilio"},
    "customer": {"number": "+15555550100"},
    "metadata": {"tenant": "acme"},
}
TRANSFER_TOOL = {
    "type": "function",
    "function": {
        "name": "transferCall",
        "description": "Transfer the caller to a human agent.",
        "parameters": {
            "type": "object",
            "properties": {"destination": {"type": "string", "enum": ["+15555550123"]}},
            "required": ["destination"],
        },
    },
}

body = {
    "model": model["model"],
    "messages": model["messages"]
    + [
        {"role": "assistant", "content": "Hi, this is Acme support. How can I help?"},
        {"role": "user", "content": "How long does delivery to Canada take?"},
    ],
    "temperature": model["temperature"],
    "max_tokens": model["maxTokens"],
    "stream": True,
    "tools": [TRANSFER_TOOL],
    **VAPI_EXTRAS,
}
headers = {"Authorization": f"Bearer {project_id}:{project_key}", **model["headers"]}

answer = ""
with httpx.stream("POST", f"{model['url']}/chat/completions", json=body, headers=headers, timeout=60) as response:
    print("Status:", response.status_code, response.headers.get("content-type"))
    if response.status_code != 200:
        sys.exit(f"Rejected: {response.read().decode()}")
    for line in response.iter_lines():
        if not line.startswith("data: ") or line == "data: [DONE]":
            continue
        for choice in json.loads(line[6:]).get("choices", []):
            answer += choice["delta"].get("content") or ""

print("Answer:", answer)
if "5" not in answer or "7" not in answer:
    sys.exit("FAIL: expected an answer grounded in the FAQ (5-7 business days)")
print("PASS: gateway accepted the Vapi-shaped request and streamed a grounded answer")
