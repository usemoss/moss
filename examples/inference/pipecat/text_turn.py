import asyncio
import sys

from loguru import logger
from pipecat.frames.frames import EndFrame, LLMMessagesAppendFrame, LLMTextFrame
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.worker import PipelineWorker
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import LLMContextAggregatorPair
from pipecat.processors.frame_processor import FrameProcessor
from pipecat.workers.runner import WorkerRunner

from bot import moss_llm

QUESTION = "How long does delivery to Canada take?"


class Collector(FrameProcessor):
    text = ""

    async def process_frame(self, frame, direction):
        await super().process_frame(frame, direction)
        if isinstance(frame, LLMTextFrame):
            self.text += frame.text
        await self.push_frame(frame, direction)


async def main():
    logger.remove()
    logger.add(sys.stderr, level="CRITICAL")

    aggregator = LLMContextAggregatorPair(LLMContext())
    collector = Collector()
    worker = PipelineWorker(Pipeline([aggregator.user(), moss_llm(), collector, aggregator.assistant()]))
    errors = []
    worker.add_event_handler("on_pipeline_error", lambda _, frame: errors.append(frame.error))
    await worker.queue_frames(
        [LLMMessagesAppendFrame(messages=[{"role": "user", "content": QUESTION}], run_llm=True), EndFrame()]
    )
    runner = WorkerRunner(handle_sigint=False)
    await runner.add_workers(worker)
    await runner.run()

    if errors:
        sys.exit(f"Request failed: {errors[0]}")
    if not collector.text:
        sys.exit("The LLM returned no text")
    print(f"Q: {QUESTION}\nA: {collector.text}")


asyncio.run(main())
