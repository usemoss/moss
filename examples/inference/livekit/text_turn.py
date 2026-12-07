import asyncio
import logging
import sys

from livekit.agents import Agent, AgentSession

from agent import INSTRUCTIONS, moss_llm

QUESTION = "How long does delivery to Canada take?"


async def main():
    logging.getLogger("livekit.agents").setLevel(logging.CRITICAL)
    async with AgentSession(llm=moss_llm()) as session:
        await session.start(Agent(instructions=INSTRUCTIONS))
        try:
            result = await session.run(user_input=QUESTION)
        except Exception as error:
            sys.exit(f"Request failed: {getattr(error, 'message', error)}")
        replies = [
            event.item.text_content
            for event in result.events
            if event.type == "message" and event.item.role == "assistant"
        ]
    if not replies:
        sys.exit("The agent did not reply")
    print(f"Q: {QUESTION}\nA: {replies[-1]}")


asyncio.run(main())
