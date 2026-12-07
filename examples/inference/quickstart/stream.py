# /// script
# requires-python = ">=3.11"
# dependencies = ["moss>=1.28.0"]
# ///
import asyncio
import os
import sys

from moss import MossInference
from moss.inference import InferenceError

project_id = os.environ.get("MOSS_PROJECT_ID")
project_key = os.environ.get("MOSS_PROJECT_KEY")
if not project_id or not project_key:
    sys.exit("Set MOSS_PROJECT_ID and MOSS_PROJECT_KEY")


async def main():
    async with MossInference(project_id, project_key) as client:
        stream = await client.responses.create(
            model="moss/fastlane-1",
            instructions="You are the support agent for Acme.",
            input="Write a one-sentence greeting for a customer.",
            stream=True,
        )
        async with stream:
            async for event in stream:
                if event.type == "response.output_text.delta":
                    print(event.delta, end="", flush=True)
        print()


try:
    asyncio.run(main())
except InferenceError as error:
    sys.exit(f"Request failed: {error}")
