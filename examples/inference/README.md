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
| [openai-migration](openai-migration/) | The diff that moves an OpenAI SDK app to Moss Inference, and what is not supported | Python (Node diff in README) | |
| [vercel-ai-sdk](vercel-ai-sdk/) | `streamText` with retrieval and a function tool | Node | Demo index |
| [langchain](langchain/) | `ChatOpenAI` with retrieval and a function tool | Python | Demo index |
| [openai-agents](openai-agents/) | An OpenAI Agents SDK agent with retrieval and a function tool | Python | Demo index |
| [livekit](livekit/) | A LiveKit voice agent with Moss Inference as the LLM | Python | Demo index; Deepgram and Cartesia keys for audio |
| [pipecat](pipecat/) | A Pipecat pipeline with Moss Inference as the LLM | Python | Demo index; Deepgram and Cartesia keys for audio |
| [vapi](vapi/) | A Vapi assistant that uses Moss Inference as its custom LLM | Python, curl | Demo index; a Vapi account |
| [retell](retell/) | A websocket bridge from Retell's Custom LLM protocol to Moss Inference | Python | Demo index; a Retell account |
| [browser-task](browser-task/) | A browser agent task through `POST /v1/tasks` | Python | Credits; a task is billed even if it fails or is cancelled |
| [eval](eval/) | Accuracy, latency and cost on a labelled question set | Python | Demo index |

The voice recipes were run against the gateway with text turns or simulated clients, not with live audio or live Vapi and Retell accounts. Each README says what was run.

## API

- Base URL: `https://inference.moss.dev/v1`
- Auth: `Authorization: Bearer <project_id>:<project_key>`. With an OpenAI SDK, the API key is `<project_id>:<project_key>`.
- Model: `moss/fastlane-1`, or an id from `GET /v1/models`
- Retrieval: header `X-Moss-Indexes: <index>[,<index>]`. `X-Moss-Cache: off` turns the reply cache off.

Full reference: https://docs.moss.dev
