# Moss Inference recipes

Runnable examples for [Moss Inference](https://docs.moss.dev/docs/inference/overview), an OpenAI-compatible LLM API with built-in retrieval. Start with [quickstart](quickstart/), then [grounded-answer](grounded-answer/), which creates the demo index most other recipes use.

## Prerequisites

- A project id and key. [Sign up](https://portal.usemoss.dev/auth/sign-up), then copy them from the [API keys page](https://portal.usemoss.dev/dashboard/settings/api-keys):

  ```bash
  export MOSS_PROJECT_ID=your_project_id
  export MOSS_PROJECT_KEY=your_project_key
  ```

  Calls are billed against the project's credits; see [pricing](https://docs.moss.dev/docs/inference/pricing).

- Python recipes: [uv](https://docs.astral.sh/uv/) with Python 3.11+. `uv run <script>` installs the script's dependencies on first run.
- Node recipes: Node 22+ and npm.
- Demo index, where the table says so: `uv run seed.py` in [grounded-answer](grounded-answer/) loads [`fixtures/faq.json`](fixtures/faq.json), a ten-document FAQ for a fictional store, into the index `moss-inference-demo-faq`.

## Recipes

| Recipe | What you get | Stack | Also needs |
| --- | --- | --- | --- |
| [quickstart](quickstart/) | First response, plain and streaming | curl, Python, Node | |
| [grounded-answer](grounded-answer/) | Answers from your documents; edit a fact and see the answer change | Python, Node | |
| [medicare-agent](medicare-agent/) | A chat agent that answers Medicare coverage questions from the official handbook, with page numbers | Python | |
| [openai-migration](openai-migration/) | The diff that moves an OpenAI SDK app to Moss Inference, and what is not supported | Python (Node diff in README) | |
| [vercel-ai-sdk](vercel-ai-sdk/) | `streamText` with retrieval and a function tool | Node | Demo index |
| [langchain](langchain/) | `ChatOpenAI` with retrieval and a function tool | Python | Demo index |
| [openai-agents](openai-agents/) | An OpenAI Agents SDK agent with retrieval and a function tool | Python | Demo index |
| [livekit](livekit/) | A LiveKit voice agent with Moss Inference as the LLM | Python | Demo index; Deepgram and Cartesia keys for audio |
| [pipecat](pipecat/) | A Pipecat pipeline with Moss Inference as the LLM | Python | Demo index; Deepgram and Cartesia keys for audio |
| [vapi](vapi/) | Set Moss Inference as the Custom LLM in the Vapi dashboard | No code | A Vapi account; demo index for the grounded step |
| [elevenlabs](elevenlabs/) | Set Moss Inference as the Custom LLM in the ElevenLabs dashboard | No code | An ElevenLabs account; demo index for the grounded step |
| [retell](retell/) | Connect Moss Inference to a Retell agent through a small websocket server | Python | Demo index; a Retell account |
| [browser-task](browser-task/) | A browser agent task through `POST /v1/tasks` | Python | |
| [eval](eval/) | Accuracy, latency and cost on a labelled question set | Python | Demo index |

API reference: https://docs.moss.dev. Error codes and rate limits: [errors and limits](https://docs.moss.dev/docs/inference/errors-and-limits).
