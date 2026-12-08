# Moss retrieval SDK

Moss retrieval is available on its own, without [Moss Inference](../README.md): an on-device semantic search SDK that you embed in your application.

Moss is a sub-10 ms semantic search runtime built for Conversational AI agents. Hybrid retrieval (semantic + Keyword Search), built-in embeddings, metadata filtering, and a WebAssembly build that runs in the browser - all from a single SDK that embeds in your application.

No network hop on the hot path. No clusters to tune. Point the SDK at Moss Cloud, load your index, and query it in **under 10 ms**. Python, TypeScript, Elixir, Go and Swift.

![Moss Python walkthrough](https://github.com/user-attachments/assets/d826023d-92d6-49ac-8e5e-81cf04d409c5)

## Quickstart

[Sign up](https://portal.usemoss.dev/auth/sign-up), then copy the project id and key from the [API keys page](https://portal.usemoss.dev/dashboard/settings/api-keys). The SDK uses the same credentials as Inference.

```bash
export MOSS_PROJECT_ID="your-project-id"
export MOSS_PROJECT_KEY="your-project-key"
```

The snippets below need Python 3.10+ or Node.js 20.4+.

### Python

```bash
pip install moss
```

Save as `quickstart.py`:

```python
import asyncio
import os

from moss import MossClient, QueryOptions


async def main():
    client = MossClient(os.environ["MOSS_PROJECT_ID"], os.environ["MOSS_PROJECT_KEY"])

    await client.create_index("support-docs", [
        {"id": "1", "text": "Refunds are processed within 3-5 business days."},
        {"id": "2", "text": "You can track your order on the dashboard."},
        {"id": "3", "text": "We offer 24/7 live chat support."},
    ])

    await client.load_index("support-docs")
    results = await client.query("support-docs", "how long do refunds take?", QueryOptions(top_k=3))

    for doc in results.docs:
        print(f"[{doc.score:.3f}] {doc.text}")
    print(f"Returned in {results.time_taken_ms} ms")


asyncio.run(main())
```

```bash
python quickstart.py
```

```text
[1.000] Refunds are processed within 3-5 business days.
```

That is the first line of the output; the other two documents and the query time follow. A second run fails because `support-docs` already exists; delete the index or change the name.

### TypeScript

```bash
npm install @moss-js/moss
```

Save as `quickstart.mjs`:

```javascript
import { MossClient } from "@moss-js/moss";

const client = new MossClient(process.env.MOSS_PROJECT_ID, process.env.MOSS_PROJECT_KEY);

await client.createIndex("support-docs", [
  { id: "1", text: "Refunds are processed within 3-5 business days." },
  { id: "2", text: "You can track your order on the dashboard." },
  { id: "3", text: "We offer 24/7 live chat support." },
]);

await client.loadIndex("support-docs");
const results = await client.query("support-docs", "how long do refunds take?", { topK: 3 });

results.docs.forEach((doc) => {
  console.log(`[${doc.score.toFixed(3)}] ${doc.text}`);
});
console.log(`Returned in ${results.timeTakenInMs} ms`);
```

```bash
node quickstart.mjs
```

## Why Moss?

**Most retrieval stacks call out to a remote vector database. The round trip alone runs 200–500 ms - enough to break a real-time conversation.**

Moss runs search and embedding *inside* your process. There's no network hop on the hot path, so query latency lands in the single digits - fast enough that retrieval disappears from the latency budget. If you're building a voice bot, a copilot, or any agent that talks to humans, that's the difference between a tool that feels alive and one that feels laggy.

## Retrieval benchmarks

End-to-end query latency (embedding + search) on 100,000 documents, 750 measured queries, top_k=5. Tested with Macbook pro (M4 Pro, 24GB).

| System | P50 | P95 | P99 | Mean |
|--------|-----|-----|-----|------|
| **Moss** | **3.1 ms** | **4.3 ms** | **5.4 ms** | **3.3 ms** |
| Pinecone | 432.6 ms | 732.1 ms | 934.2 ms | 485.8 ms |
| Qdrant | 597.6 ms | 682.0 ms | 771.4 ms | 596.5 ms |
| ChromaDB | 351.8 ms | 423.5 ms | 538.5 ms | 358.0 ms |

Moss includes embedding in the measurement — competitors use an external embedding service ([modal](https://modal.com/docs/examples/text_embeddings_inference)). Pinecone and Qdrant use cloud search.

> [Reproduce these benchmarks →](../benchmarks/)

Moss isn't a database! It's a **search runtime**. You don't manage clusters, tune HNSW parameters, or worry about sharding. You index documents, load them into the runtime, and query. That's it.

## Features

- **Sub-10 ms semantic search** - single-digit-ms p99 in our [benchmarks](#retrieval-benchmarks)
- **Hybrid search** - semantic + keyword in a single query
- **Built-in embedding models** - no OpenAI key required (or bring your own)
- **Metadata filtering** - `$eq`, `$and`, `$in`, `$near` operators
- **Runs in the browser too** - separate WebAssembly SDK ([`@moss-dev/moss-web`](https://www.npmjs.com/package/@moss-dev/moss-web)) for client-side semantic search with no server
- **Data connectors** - ingest directly from SQLite, MongoDB, MySQL, Supabase, DynamoDB, S3, Hugging Face datasets and ZeroEntropy ([`packages/moss-data-connector/`](../packages/moss-data-connector/))
- **CLI** - manage indexes and query from the terminal ([`moss-cli`](https://docs.moss.dev/docs/integrations/moss-cli))
- **SDKs** - Python (3.10+), TypeScript / Node.js (20.4+), Elixir, Go and Swift in [`sdks/`](../sdks/), plus a C library ([`libmoss`](https://github.com/usemoss/moss/releases))
- **Framework integrations** - LangChain, DSPy, LlamaIndex, Pipecat, LiveKit, Vapi, ElevenLabs, Strands Agents

## Examples

Working examples you can copy into your project:

- SDK samples: [Python](../examples/python/), [TypeScript](../examples/javascript/), [browser / WASM](../examples/javascript-web/), [C](../examples/c/), [Go](../examples/go/), [iOS](../examples/ios/), [classification](../examples/python-classification/)
- Voice agents: [airline PNR lookup](../examples/voice-agents/airline-pnr/) and [mortgage lending](../examples/voice-agents/mortgage-lending/)
- Framework integrations: [`examples/cookbook/`](../examples/cookbook/), listed under [Integrations](#integrations)
- Apps: [`apps/`](../apps/) has the Next.js search UI, voice agents for Pipecat, Vapi, ElevenLabs, LiveKit, Agora and TEN, a LlamaIndex backend, and Bun and Docker examples
- Experiments and community demos: [`moss-live-labs/`](../moss-live-labs/)

The commands below start from the repository root.

### Run the Python examples

```bash
cd examples/python
pip install -r requirements.txt
cp ../../.env.example .env   # Add your credentials
python load_and_query_sample.py
```

### Run the TypeScript examples

```bash
cd examples/javascript
npm install
cp ../../.env.example .env   # Add your credentials
npx tsx load_and_query_sample.ts
```

Both samples query the index named in `MOSS_INDEX_NAME`. [`.env.example`](../.env.example) sets it to `support-docs`, the index the quickstart above creates.

### Run the Next.js app

```bash
cd apps/next-js
npm install
cp ../../.env.example .env   # Add your credentials
npm run dev                  # Open http://localhost:3000
```

### Run the Pipecat voice agent

Sub-10 ms retrieval plugged into [Pipecat's](https://github.com/pipecat-ai/pipecat) real-time voice pipeline — a customer support agent that actually keeps up with conversation.

```bash
cd apps/pipecat-moss/pipecat-quickstart
# See README for setup and Pipecat Cloud deployment
```

### Run the fully-local voice agent (Ollama + Moss + Pipecat)

A privacy-first voice AI stack: **Ollama** for LLM inference, **Moss** for retrieval, **Pipecat** for real-time audio - the LLM and retrieval both run on your machine.

```bash
cd apps/pipecat-moss/ollama-local
docker compose up
```

Full API reference: [docs.moss.dev](https://docs.moss.dev).

## Integrations

| Framework | Status | Example |
|-----------|--------|---------|
| [LangChain](https://github.com/langchain-ai/langchain) | Available | [`examples/cookbook/langchain/`](../examples/cookbook/langchain/) |
| [DSPy](https://github.com/stanfordnlp/dspy) | Available | [`examples/cookbook/dspy/`](../examples/cookbook/dspy/) |
| [LlamaIndex](https://github.com/run-llama/llama_index) | Available | [`apps/moss-llamaindex/`](../apps/moss-llamaindex/) |
| [CrewAI](https://github.com/crewAIInc/crewAI) | Available | [`examples/cookbook/crewai/`](../examples/cookbook/crewai/) |
| [AutoGen](https://github.com/microsoft/autogen) | Available | [`examples/cookbook/autogen/`](../examples/cookbook/autogen/) |
| [Haystack](https://github.com/deepset-ai/haystack) | Available | [`examples/cookbook/haystack/`](../examples/cookbook/haystack/) |
| [Mastra](https://mastra.ai) | Available | [`examples/cookbook/mastra/`](../examples/cookbook/mastra/) |
| [Pydantic AI](https://ai.pydantic.dev) | Available | [`examples/cookbook/pydantic-ai/`](../examples/cookbook/pydantic-ai/) |
| [Pipecat](https://github.com/pipecat-ai/pipecat) | Available | [`apps/pipecat-moss/`](../apps/pipecat-moss/) |
| [LiveKit](https://github.com/livekit/livekit) | Available | [`apps/livekit-moss-vercel/`](../apps/livekit-moss-vercel/) |
| [Vapi](https://vapi.ai) | Available | [`apps/vapi-moss/`](../apps/vapi-moss/) |
| [ElevenLabs](https://elevenlabs.io) | Available | [`apps/elevenlabs-moss/`](../apps/elevenlabs-moss/) |
| [Agora](https://www.agora.io/) | Available | [`apps/agora-moss/`](../apps/agora-moss/) (MCP) and [`apps/agora-custom-llm-moss/`](../apps/agora-custom-llm-moss/) (custom-llm: ambient + tool-call) |
| [TEN Framework](https://github.com/ten-framework/ten-framework) | Available | [`apps/ten-moss/`](../apps/ten-moss/) (ambient + tool-call) |
| [Strands Agents](https://github.com/strands-agents/sdk-python) | Available | [`packages/strands-agents-moss/`](../packages/strands-agents-moss/) |
| [Langflow](https://github.com/langflow-ai/langflow) | Available | [`examples/cookbook/langflow/`](../examples/cookbook/langflow/) |
| [Next.js](https://nextjs.org) | Available | [`apps/next-js/`](../apps/next-js/) |
| [VitePress](https://vitepress.dev) | Available | [`packages/vitepress-plugin-moss/`](../packages/vitepress-plugin-moss/) |
| [Vercel AI SDK](https://sdk.vercel.ai) | Available | [`examples/cookbook/vercel-ai-sdk/`](../examples/cookbook/vercel-ai-sdk/) |
| [n8n](https://n8n.io) | Available | [`packages/n8n-nodes-moss/`](../packages/n8n-nodes-moss/) |

## Architecture

The SDK searches the same indexes as Moss Inference, inside your app. It downloads an index and holds it in memory. After that, queries don't leave your process - that's where the sub-10 ms latency comes from. Load the index with `auto_refresh` (`autoRefresh` in JavaScript) to keep it in sync with Moss Cloud.

- **Server-side** - `moss` (Python) and `@moss-js/moss` (Node.js 20.4+) run in your backend.
- **Browser** - `@moss-dev/moss-web` runs queries client-side in WebAssembly. See [`examples/javascript-web/`](../examples/javascript-web/).

The source and samples of each JavaScript, Python and Elixir SDK release are in [`sdks/`](../sdks/).

## Contributing

Planned work on the SDK, its integrations and its connectors is in the [roadmap](../ROADMAP.md#search-sdk). Read the [Contributing Guide](../CONTRIBUTING.md) before you open a pull request.
