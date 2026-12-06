# Pipecat voice agent

A [Pipecat](https://docs.pipecat.ai) pipeline with Moss Inference as the LLM, answering from the demo index named in the `X-Moss-Indexes` header.

- `bot.py` is the voice pipeline: WebRTC transport, Deepgram STT, Moss Inference, Cartesia TTS. The LLM is Pipecat's `OpenAILLMService` pointed at the gateway. Use this class, not `OpenAIResponsesLLMService`.
- `text_turn.py` runs one text turn through the same LLM, with no audio.

The gateway retrieves on every turn, so don't also add a Moss search tool or retrieval processor unless you want two retrievals.

Needs `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` ([setup](../README.md#prerequisites)), the demo index (`uv run seed.py` in [grounded-answer](../grounded-answer)) and [uv](https://docs.astral.sh/uv/).

## Text turn

```bash
uv run text_turn.py
```

```text
Q: How long does delivery to Canada take?
A: Standard delivery to Canada takes 5–7 business days.
```

## Voice

```bash
export DEEPGRAM_API_KEY=your_deepgram_key
export CARTESIA_API_KEY=your_cartesia_key
uv run bot.py
```

Open http://localhost:7860 and allow the microphone.

Only the text turn was run against the gateway; the audio path was not run. Tested with `pipecat-ai` 1.18.0.
