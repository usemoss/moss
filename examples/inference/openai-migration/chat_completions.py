# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=1.66"]
# ///
import os
import sys

from openai import OpenAI, OpenAIError

project_id = os.environ.get("MOSS_PROJECT_ID")
project_key = os.environ.get("MOSS_PROJECT_KEY")
if not project_id or not project_key:
    sys.exit("Set MOSS_PROJECT_ID and MOSS_PROJECT_KEY")

client = OpenAI(
    base_url="https://inference.moss.dev/v1",
    api_key=f"{project_id}:{project_key}",
)

try:
    stream = client.chat.completions.create(
        model="moss/fastlane-1",
        messages=[
            {"role": "system", "content": "You are the support agent for Acme."},
            {"role": "user", "content": "Write a one-sentence greeting for a customer."},
        ],
        stream=True,
    )
    for chunk in stream:
        if chunk.choices:
            print(chunk.choices[0].delta.content or "", end="", flush=True)
except OpenAIError as error:
    sys.exit(f"Request failed: {error}")

print()
