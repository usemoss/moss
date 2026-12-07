import os
import sys

from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.frames.frames import LLMMessagesAppendFrame
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.worker import PipelineWorker
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import (
    LLMContextAggregatorPair,
    LLMUserAggregatorParams,
)
from pipecat.runner.run import main as runner_main
from pipecat.runner.types import RunnerArguments
from pipecat.runner.utils import create_transport
from pipecat.services.cartesia.tts import CartesiaTTSService
from pipecat.services.deepgram.stt import DeepgramSTTService
from pipecat.services.openai.llm import OpenAILLMService
from pipecat.transports.base_transport import BaseTransport, TransportParams
from pipecat.workers.runner import WorkerRunner

INDEX = "moss-inference-demo-faq"
INSTRUCTIONS = (
    "You are the voice support agent for Acme. Answer only from the facts provided, "
    "in one or two short spoken sentences. If they do not contain the answer, say you "
    "don't have that information."
)
CARTESIA_VOICE = "71a7ad14-091c-4e8e-a314-022ece01c121"


def moss_llm() -> OpenAILLMService:
    project_id = os.environ.get("MOSS_PROJECT_ID")
    project_key = os.environ.get("MOSS_PROJECT_KEY")
    if not project_id or not project_key:
        sys.exit("Set MOSS_PROJECT_ID and MOSS_PROJECT_KEY")
    return OpenAILLMService(
        base_url="https://inference.moss.dev/v1",
        api_key=f"{project_id}:{project_key}",
        default_headers={"X-Moss-Indexes": INDEX},
        settings=OpenAILLMService.Settings(model="moss/fastlane-1", system_instruction=INSTRUCTIONS),
    )


def build_worker(transport: BaseTransport) -> PipelineWorker:
    stt = DeepgramSTTService(api_key=os.environ["DEEPGRAM_API_KEY"])
    tts = CartesiaTTSService(
        api_key=os.environ["CARTESIA_API_KEY"],
        settings=CartesiaTTSService.Settings(voice=CARTESIA_VOICE),
    )
    aggregator = LLMContextAggregatorPair(
        LLMContext(),
        user_params=LLMUserAggregatorParams(vad_analyzer=SileroVADAnalyzer()),
    )
    return PipelineWorker(
        Pipeline([transport.input(), stt, aggregator.user(), moss_llm(), tts, transport.output(), aggregator.assistant()])
    )


async def bot(runner_args: RunnerArguments):
    missing = [name for name in ("DEEPGRAM_API_KEY", "CARTESIA_API_KEY") if not os.environ.get(name)]
    if missing:
        sys.exit(f"Set {' and '.join(missing)}")

    transport = await create_transport(
        runner_args,
        {"webrtc": lambda: TransportParams(audio_in_enabled=True, audio_out_enabled=True)},
    )
    worker = build_worker(transport)

    @transport.event_handler("on_client_connected")
    async def on_client_connected(transport, client):
        greet = [{"role": "user", "content": "Greet me and ask how you can help."}]
        await worker.queue_frames([LLMMessagesAppendFrame(messages=greet, run_llm=True)])

    @transport.event_handler("on_client_disconnected")
    async def on_client_disconnected(transport, client):
        await worker.cancel()

    runner = WorkerRunner(handle_sigint=runner_args.handle_sigint)
    await runner.add_workers(worker)
    await runner.run()


if __name__ == "__main__":
    runner_main()
