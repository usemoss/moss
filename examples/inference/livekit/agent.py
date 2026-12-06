import os
import sys

from livekit.agents import Agent, AgentServer, AgentSession, JobContext, cli
from livekit.plugins import cartesia, deepgram, openai, silero

INDEX = "moss-inference-demo-faq"
INSTRUCTIONS = (
    "You are the voice support agent for Acme. Answer only from the facts provided, "
    "in one or two short spoken sentences. If they do not contain the answer, say you "
    "don't have that information."
)


def moss_llm() -> openai.LLM:
    project_id = os.environ.get("MOSS_PROJECT_ID")
    project_key = os.environ.get("MOSS_PROJECT_KEY")
    if not project_id or not project_key:
        sys.exit("Set MOSS_PROJECT_ID and MOSS_PROJECT_KEY")
    return openai.LLM(
        model="moss/fastlane-1",
        base_url="https://inference.moss.dev/v1",
        api_key=f"{project_id}:{project_key}",
        extra_headers={"X-Moss-Indexes": INDEX},
    )


server = AgentServer()


@server.rtc_session()
async def entrypoint(ctx: JobContext):
    session = AgentSession(
        llm=moss_llm(),
        stt=deepgram.STT(),
        tts=cartesia.TTS(),
        vad=silero.VAD.load(),
    )
    await session.start(agent=Agent(instructions=INSTRUCTIONS), room=ctx.room)
    await session.generate_reply(instructions="Greet the caller and ask how you can help.")


if __name__ == "__main__":
    cli.run_app(server)
