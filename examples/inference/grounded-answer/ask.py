# /// script
# requires-python = ">=3.11"
# dependencies = ["moss>=1.28.0"]
# ///
import asyncio
import os
import sys

from moss import MossInference
from moss.inference import InferenceError

INDEX = "moss-inference-demo-faq"
QUESTIONS = [
    "How long does delivery to Canada take?",
    "Do you offer gift wrapping?",
]

project_id = os.environ.get("MOSS_PROJECT_ID")
project_key = os.environ.get("MOSS_PROJECT_KEY")
if not project_id or not project_key:
    sys.exit("Set MOSS_PROJECT_ID and MOSS_PROJECT_KEY")


async def main():
    async with MossInference(project_id, project_key) as client:
        for question in QUESTIONS:
            response = await client.responses.create(
                model="moss/fastlane-1",
                instructions=(
                    "You are the support agent for Acme. Answer only from the facts provided. "
                    "If they do not contain the answer, say you don't have that information."
                ),
                input=question,
                indexes=[INDEX],
                cache="--no-cache" not in sys.argv,
            )
            print(f"Q: {question}\nA: {response.output_text}\n")


try:
    asyncio.run(main())
except InferenceError as error:
    sys.exit(f"Request failed: {error}")
