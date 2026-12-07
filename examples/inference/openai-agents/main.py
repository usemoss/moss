# /// script
# requires-python = ">=3.11"
# dependencies = ["openai-agents>=0.26,<1"]
# ///
import asyncio
import os
import sys

from agents import Agent, OpenAIResponsesModel, Runner, function_tool, set_tracing_disabled
from agents.exceptions import AgentsException
from openai import AsyncOpenAI, OpenAIError

project_id = os.environ.get("MOSS_PROJECT_ID")
project_key = os.environ.get("MOSS_PROJECT_KEY")
if not project_id or not project_key:
    sys.exit("Set MOSS_PROJECT_ID and MOSS_PROJECT_KEY")

set_tracing_disabled(True)

client = AsyncOpenAI(
    base_url="https://inference.moss.dev/v1",
    api_key=f"{project_id}:{project_key}",
    default_headers={"X-Moss-Indexes": "moss-inference-demo-faq"},
)


@function_tool
def lookup_order(order_id: str) -> dict:
    """Look up the status of an Acme order by its id."""
    return {"order_id": order_id, "status": "shipped", "carrier": "UPS", "eta": "2026-01-15"}


agent = Agent(
    name="Acme support",
    instructions=(
        "You are the support agent for Acme. Answer only from the facts provided or from tool results. "
        "If they do not contain the answer, say you don't have that information."
    ),
    model=OpenAIResponsesModel(model="moss/fastlane-1", openai_client=client),
    tools=[lookup_order],
)


async def ask(question):
    print(f"Q: {question}")
    answering = False
    result = Runner.run_streamed(agent, question)
    async for event in result.stream_events():
        if event.type == "raw_response_event" and event.data.type == "response.output_text.delta":
            if not answering:
                print("A: ", end="")
            answering = True
            print(event.data.delta, end="", flush=True)
        elif event.type == "run_item_stream_event" and event.item.type == "tool_call_item":
            print(f"[tool call] {event.item.raw_item.name}({event.item.raw_item.arguments})")
        elif event.type == "run_item_stream_event" and event.item.type == "tool_call_output_item":
            print(f"[tool result] {event.item.output}")
    print("\n")


async def main():
    await ask("How long does delivery to Canada take?")
    await ask("Where is my order A1001?")


try:
    asyncio.run(main())
except (OpenAIError, AgentsException) as error:
    sys.exit(f"Request failed: {error}")
