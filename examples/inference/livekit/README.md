# LiveKit voice agent

A [LiveKit Agents](https://docs.livekit.io/agents/) agent with Moss Inference as the LLM, answering from the demo index named in the `X-Moss-Indexes` header.

- `agent.py` is the voice agent: Deepgram STT, Moss Inference, Cartesia TTS, Silero VAD. The LLM is the OpenAI plugin's `openai.LLM` pointed at the gateway. Use this class, not `openai.responses.LLM`.
- `text_turn.py` runs one text turn through an `AgentSession` with the same LLM and instructions, with no audio and no LiveKit server.

The gateway retrieves on every turn, so don't also add a Moss search tool unless you want two retrievals.

Needs `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` ([setup](../README.md#prerequisites)), the demo index (`uv run seed.py` in [grounded-answer](../grounded-answer)) and [uv](https://docs.astral.sh/uv/).

## Text turn

```bash
uv run text_turn.py
```

```text
Q: How long does delivery to Canada take?
A: Standard delivery to Canada takes 5 to 7 business days.
```

## Voice

```bash
export DEEPGRAM_API_KEY=your_deepgram_key
export CARTESIA_API_KEY=your_cartesia_key
uv run agent.py console
```

`console` talks through your microphone and speakers without a LiveKit server. `uv run agent.py dev` connects to your LiveKit project and also needs `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET`.

Only the text turn was run against the gateway; the audio path was not run. Tested with `livekit-agents` 1.9.1.
