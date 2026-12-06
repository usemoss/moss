# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=1.66"]
# ///
import os
import sys

from openai import OpenAI, OpenAIError

INDEX = "moss-inference-demo-faq"
QUESTIONS = [
    "How long does delivery to Canada take?",
    "Do you offer gift wrapping?",
]

project_id = os.environ.get("MOSS_PROJECT_ID")
project_key = os.environ.get("MOSS_PROJECT_KEY")
if not project_id or not project_key:
    sys.exit("Set MOSS_PROJECT_ID and MOSS_PROJECT_KEY")

headers = {"X-Moss-Indexes": INDEX}
if "--no-cache" in sys.argv:
    headers["X-Moss-Cache"] = "off"

client = OpenAI(
    base_url="https://inference.moss.dev/v1",
    api_key=f"{project_id}:{project_key}",
    default_headers=headers,
)

for question in QUESTIONS:
    try:
        response = client.responses.create(
            model="moss/fastlane-1",
            instructions=(
                "You are the support agent for Acme. Answer only from the facts provided. "
                "If they do not contain the answer, say you don't have that information."
            ),
            input=question,
        )
    except OpenAIError as error:
        sys.exit(f"Request failed: {error}")
    print(f"Q: {question}\nA: {response.output_text}\n")
