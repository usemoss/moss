# /// script
# requires-python = ">=3.11"
# dependencies = ["langchain-openai>=1.8,<2"]
# ///
import os
import sys

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from openai import OpenAIError

project_id = os.environ.get("MOSS_PROJECT_ID")
project_key = os.environ.get("MOSS_PROJECT_KEY")
if not project_id or not project_key:
    sys.exit("Set MOSS_PROJECT_ID and MOSS_PROJECT_KEY")


@tool
def lookup_order(order_id: str) -> dict:
    """Look up the status of an Acme order by its id."""
    return {"order_id": order_id, "status": "shipped", "carrier": "UPS", "eta": "2026-01-15"}


llm = ChatOpenAI(
    model="moss/fastlane-1",
    base_url="https://inference.moss.dev/v1",
    api_key=f"{project_id}:{project_key}",
    default_headers={"X-Moss-Indexes": "moss-inference-demo-faq"},
).bind_tools([lookup_order])

SYSTEM = SystemMessage(
    "You are the support agent for Acme. Answer only from the facts provided or from tool results. "
    "If they do not contain the answer, say you don't have that information."
)


def ask(question):
    print(f"Q: {question}")
    messages = [SYSTEM, HumanMessage(question)]
    while True:
        reply = None
        for chunk in llm.stream(messages):
            if chunk.text:
                prefix = "" if reply and reply.text else "A: "
                print(prefix + chunk.text, end="", flush=True)
            reply = chunk if reply is None else reply + chunk
        messages.append(reply)
        if not reply.tool_calls:
            break
        for call in reply.tool_calls:
            result = lookup_order.invoke(call["args"])
            print(f"[tool call] {call['name']}({call['args']})")
            print(f"[tool result] {result}")
            messages.append(ToolMessage(str(result), tool_call_id=call["id"]))
    print("\n")


try:
    ask("How long does delivery to Canada take?")
    ask("Where is my order A1001?")
except OpenAIError as error:
    sys.exit(f"Request failed: {error}")
