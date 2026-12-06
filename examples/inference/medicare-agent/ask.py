# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=1.66"]
# ///
import os
import sys

from openai import OpenAI, OpenAIError

INDEX = "moss-inference-demo-medicare"
INSTRUCTIONS = """You answer Medicare coverage questions from passages of the handbook "Medicare & You 2027".
A short follow-up question continues the topic of the previous one. Check every passage, including its ranges of days and dates, before you answer.
Answer only from the handbook passages, in one to three plain sentences. Include any deductible or condition the passage attaches.
End with the page number in the brackets of each passage you used, like (page 12).
Every dollar amount needs its year, like "$50 in 2026". If a passage names a year for one amount, its other amounts are for that year too. If asked about 2027 and the passage has only the 2026 amount, give that and say the 2027 amount isn't in the passages.
If no passage answers the question, reply only that the handbook passages don't cover it. Do not answer from general knowledge."""

project_id = os.environ.get("MOSS_PROJECT_ID")
project_key = os.environ.get("MOSS_PROJECT_KEY")
if not project_id or not project_key:
    sys.exit("Set MOSS_PROJECT_ID and MOSS_PROJECT_KEY")

client = OpenAI(
    base_url="https://inference.moss.dev/v1",
    api_key=f"{project_id}:{project_key}",
    default_headers={"X-Moss-Indexes": INDEX},
)
history = []


def ask(question):
    history.append({"role": "user", "content": question})
    answer = ""
    stream = client.responses.create(
        model="moss/fastlane-1",
        instructions=INSTRUCTIONS,
        input=history,
        temperature=0,
        stream=True,
    )
    for event in stream:
        if event.type == "response.output_text.delta":
            print(event.delta, end="", flush=True)
            answer += event.delta
        elif event.type == "response.failed":
            sys.exit(f"\nRequest failed: {event.response.error.message}")
    print("\n")
    history.append({"role": "assistant", "content": answer})


try:
    if len(sys.argv) > 1:
        ask(" ".join(sys.argv[1:]))
    else:
        while question := input("You: ").strip():
            ask(question)
except OpenAIError as error:
    sys.exit(f"Request failed: {error}")
except (EOFError, KeyboardInterrupt):
    print()
