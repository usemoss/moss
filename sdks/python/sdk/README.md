# Moss client library for Python

`moss` enables **private, on-device semantic search** in your Python applications with cloud storage capabilities.

Built for developers who want **instant, memory-efficient, privacy-first AI features** with seamless cloud integration.

## ✨ Features

- ⚡ **On-Device Vector Search** - Sub-millisecond retrieval with zero network latency
- 🔍 **Semantic, Keyword & Hybrid Search** - Embedding search blended with Keyword matching
- ☁️ **Cloud Storage Integration** - Automatic index synchronization with cloud storage
- 📦 **Multi-Index Support** - Manage multiple isolated search spaces
- 🛡️ **Privacy-First by Design** - Computation happens locally. Indexes sync to the cloud, and usage telemetry is sent (see [Telemetry](#telemetry))
- 🚀 **High-Performance Rust Core** - Built on optimized Rust bindings for maximum speed
- 🧠 **Custom Embedding Overrides** - Provide your own document and query vectors when you need full control

## 📦 Installation

```bash
pip install moss
```

## 🚀 Quick Start

```python
import asyncio
from moss import MossClient, DocumentInfo, QueryOptions

async def main():
    # Initialize search client with project credentials
    client = MossClient("your-project-id", "your-project-key")

    # Prepare documents to index
    documents = [
        DocumentInfo(
            id="doc1",
            text="How do I track my order? You can track your order by logging into your account.",
            metadata={"category": "shipping"}
        ),
        DocumentInfo(
            id="doc2", 
            text="What is your return policy? We offer a 30-day return policy for most items.",
            metadata={"category": "returns"}
        ),
        DocumentInfo(
            id="doc3",
            text="How can I change my shipping address? Contact our customer service team.",
            metadata={"category": "support"}
        )
    ]

    # Create an index with documents (syncs to cloud)
    index_name = "faqs"
    await client.create_index(index_name, documents)  # Defaults to moss-minilm
    print("Index created and synced to cloud!")

    # Load the index (from cloud or local cache)
    await client.load_index(index_name)

    # Search the index
    result = await client.query(
        index_name,
        "How do I return a damaged product?",
        QueryOptions(top_k=3, alpha=0.6),
    )

    # Display results
    print(f"Query: {result.query}")
    for doc in result.docs:
        print(f"Score: {doc.score:.4f}")
        print(f"ID: {doc.id}")
        print(f"Text: {doc.text}")
        print("---")

asyncio.run(main())
```

### Scores and `min_score`

Each result's `score` is its relevance to the query from 0 to 1. Results are
ordered by hybrid relevance, so a lower result can show a higher score. Scores
depend on the embedding model: tune `min_score` on your own queries.

`QueryOptions(min_score=0.5)` drops results whose score is below 0.5; a query
returns up to `top_k` results that clear it, in hybrid order. It takes a value
from 0 to 1. Keyword-only queries (`alpha=0.0`) have no embedding to score
against: every result scores 0.0 and `min_score` raises an error.

## 🔥 Example Use Cases

- Smart knowledge base search with cloud backup
- Realtime Voice AI agents with persistent indexes
- Personal note-taking search with sync across devices
- Private in-app AI features with cloud storage
- Local semantic search in edge devices, fully on-device

## Available Models

- `moss-minilm`: Lightweight model optimized for speed and efficiency
- `moss-mediumlm`: Balanced model offering higher accuracy with reasonable performance

## 🔧 Getting Started

### Prerequisites

- Python 3.10 or higher
- Valid Moss project credentials

### Environment Setup

1. **Install the package:**

```bash
pip install moss
```

2. **Get your credentials:**

Sign in to the [Moss portal](https://portal.usemoss.dev), copy your project ID and create a key on the **API Keys** page.

3. **Pass them to the client:**

`MossClient` takes the project ID and key as arguments. Where they come from is your choice; the example below reads them from environment variables:

```bash
export MOSS_PROJECT_ID="your-project-id"
export MOSS_PROJECT_KEY="your-project-key"
# Optional: override the manage API host (defaults to https://service.usemoss.dev)
export MOSS_CLOUD_API_BASE_URL="https://service.usemoss.dev"
```

### Basic Usage

```python
import asyncio
import os
from moss import MossClient, DocumentInfo, QueryOptions

async def main():
    # Initialize client
    client = MossClient(os.environ["MOSS_PROJECT_ID"], os.environ["MOSS_PROJECT_KEY"])
    
    # Create and populate an index
    documents = [
        DocumentInfo(id="1", text="Python is a programming language"),
        DocumentInfo(id="2", text="Machine learning with Python is popular"),
    ]
    
    await client.create_index("my-docs", documents)
    await client.load_index("my-docs")
    
    # Search
    results = await client.query(
        "my-docs",
        "programming language",
        QueryOptions(alpha=1.0),
    )
    for doc in results.docs:
        print(f"{doc.id}: {doc.text} (score: {doc.score:.3f})")

asyncio.run(main())
```

### Hybrid Search Controls

`alpha` lets you decide how much weight to give semantic similarity versus keyword relevance when running `query()`:

```python
# Pure keyword search
await client.query("my-docs", "programming language", QueryOptions(alpha=0.0))

# Mixed results (default 0.8 => semantic heavy)
await client.query("my-docs", "programming language")

# Pure embedding search
await client.query("my-docs", "programming language", QueryOptions(alpha=1.0))
```

Pick any value between 0.0 and 1.0 to tune the blend for your use case.

### Disk cache

Pass `cache_path` to persist the downloaded index to disk. Later loads reuse the
cached copy while the cloud version is unchanged, so restarts skip the download.
Auto-refresh writes through to the same cache. Each load still contacts the cloud
to check for a newer version.

```python
await client.load_index(
    "my-docs",
    auto_refresh=True,
    polling_interval_in_seconds=300,
    cache_path="/var/cache/moss",
)
```

Set `cache_path` once on the client to make it the default for every load. A
per-call `cache_path` overrides it, and both override the native default
(`~/.moss`). The chosen directory also holds the `.moss-device-id` file that
keys Monthly Active Device billing.

```python
client = MossClient(
    "your-project-id",
    "your-project-key",
    cache_path="/var/cache/moss",
)

# Uses /var/cache/moss.
await client.load_index("my-docs", auto_refresh=True)

# Overrides it for this load only.
await client.load_index("other-docs", cache_path="/tmp/moss")
```

### Keep models between clients

Clients in one process share each embedding model that `load_index` or
`load_indexes` opens, and closing the last client that uses a model frees it. If
you create a client per call or request, pass `keep_models=True` so the next
client of the project reuses the model instead of opening it again. A kept model
stays loaded until the grant it was opened under is within 30 seconds of expiring,
at most about four and a half minutes after it was opened. A model that only a
session loads is not kept.

```python
async with MossClient("your-project-id", "your-project-key", keep_models=True) as client:
    await client.load_index("my-docs", cache_path="/var/cache/moss")
    results = await client.query("my-docs", "programming language")
```

### Forking servers

A client built before `os.fork()` works in each forked worker, as under gunicorn
`--preload`, a Celery prefork pool or `multiprocessing` with the fork start method.
The worker keeps the indexes the parent loaded, starts its own runtime, connections
and telemetry, and opens its own embedding model on first use. Auto refresh of an
index loaded before the fork stays in the parent, so a worker sees a newer version
after `load_index`. Fork only while no other thread is inside a call on the client,
as a gunicorn master does after it loads the app. A worker forked while a query or
load ran loads its indexes again.

```python
client = MossClient("your-project-id", "your-project-key")
asyncio.run(client.load_index("my-docs"))  # once, in the gunicorn master


async def search(text: str):  # in each worker
    return await client.query("my-docs", text)
```

### Offline-tolerant load

With a `cache_path` set and a snapshot already on disk, a load whose cloud
metadata check fails on a transport error (unreachable network, timeout) serves
the cached snapshot instead of failing, so a restart during an outage still
answers queries. The probe uses a few-second budget, not the full retry window,
and the load starts a refresh poller so the index self-heals when the cloud
returns. A real "index not found" (404) still fails, so a deleted index does not
resurrect from cache.

A load served this way opens the index, but a built-in embedding model cannot be
opened until the Moss cloud is reachable, so text queries with `alpha` above 0
fail until then. Keyword-only queries (`alpha=0.0`) and queries that pass their
own `embedding` keep working, and a later refresh or query warms the model once
the cloud returns.

`was_served_stale(name)` reports whether an index is currently served from such a
snapshot; it clears once a refresh reconfirms it against the cloud.

```python
await client.load_index("my-docs", cache_path="/var/cache/moss")
if await client.was_served_stale("my-docs"):
    # Serving a cached copy; the cloud was unreachable at load.
    ...
```

### Save a session to disk

`client.session(name)` opens a local session index. `save_to_disk(cache_path)`
writes it under `<cache_path>/<name>/`, and `load_from_disk(cache_path)` restores
it into a later session with the same name and returns the number of documents
loaded. Open that session with `auto_load_on_init=False`: it then skips the cloud
index load that the snapshot would replace, so the restore downloads no index. A
failed or interrupted save leaves the last saved snapshot loadable. A relative
`cache_path` resolves against the current working directory, and `~` is not expanded.

```python
session = await client.session("memory")
await session.add_docs([DocumentInfo(id="refund", text="Customer requested a refund")])
await session.save_to_disk("/var/cache/moss")
await session.close()

restored = await client.session("memory", auto_load_on_init=False)
await restored.load_from_disk("/var/cache/moss")
results = await restored.query("refund")
```

Without `cache_path`, `save_to_disk()` and `load_from_disk()` use
`sessions/<project id>/` under the first of these that is set:

1. the client's `cache_path` (`MossClient(..., cache_path=...)`)
2. the `MOSS_SESSION_CACHE_PATH` environment variable, which only session snapshots
   read: the index cache and the model cache ignore it
3. `moss` in the default cache directory: `~/.cache/moss` on macOS and Linux,
   `%LOCALAPPDATA%\moss` on Windows

A snapshot that an older core saved for a built-in model has no model artifact
identity. `load_from_disk` rebuilds it for a session opened with the same model:
the stored documents are re-embedded with the current model and the upgraded
snapshot is saved back, so the rebuild runs once per device. It needs the cloud
for the model. When the model cannot be loaded, it raises `MossError` with code
`MODEL_UNAVAILABLE` and changes nothing, so retry later. Pass
`rebuild_legacy=False` to load such a snapshot as a custom-model session, whose
queries need an explicit embedding.

### Multi-index search

Search several loaded indexes in one call and get the global top-K back, with
each result tagged by its source `index_name`. All indexes must be loaded
locally and share the same embedding model.

```python
loaded = await client.load_indexes(["products", "reviews"])
if not loaded.loaded:
    raise RuntimeError(f"no indexes loaded: {loaded.failed}")

results = await client.query_multi_index(
    loaded.loaded,
    "noise cancelling headphones",
    QueryOptions(top_k=5, alpha=0.5),
)
for doc in results.docs:
    print(f"[{doc.index_name}] {doc.id}: {doc.text} (score: {doc.score:.3f})")

await client.unload_indexes(loaded.loaded)
```

`alpha` works exactly as in `query()` (default 0.8): `1.0` is embedding-only,
`0.0` is keyword-only, and anything in between blends both with Reciprocal
Rank Fusion. Keyword scoring runs each index's own BM25 and merges each index's
raw hits before fusion; because BM25 statistics stay per-corpus, cross-index
keyword ranking is approximate. `top_k` caps the merged result, not each index,
and `filter` applies to every index. `load_indexes` is best-effort: names that
fail are reported in `failed` without rolling back the ones that loaded.

### Web sources

POST the existing `/v1/manage` web-source actions and return typed results.
Poll `job_id` with `get_job_status`. Set `MOSS_CLOUD_API_BASE_URL` to send manage calls
to a non-default host (defaults to `https://service.usemoss.dev`).

```python
created = await client.create_web_source(
    "https://docs.example.com",
    "knowledge-base",
    max_pages=200,
    refresh_cadence="weekly",
)
await client.get_job_status(created.job_id)

sources = await client.list_web_sources(index_name="knowledge-base")
source = await client.get_web_source(created.id)
updated = await client.update_web_source(created.id, refresh_cadence="daily")
# updated.job_id is set when resync=True enqueued a crawl.
resync = await client.resync_web_source(created.id)
deleted = await client.delete_web_source(created.id)
# deleted.purge_job_id is set when a purge was enqueued.
```

### Metadata filtering

You can pass a metadata filter directly to `query()` after loading an index locally:

```python
results = await client.query(
    "my-docs",
    "running shoes",
    QueryOptions(top_k=5, alpha=0.6),
    filter={
        "$and": [
            {"field": "category", "condition": {"$eq": "shoes"}},
            {"field": "price", "condition": {"$lt": "100"}},
        ]
    },
)
```

For a complete runnable example, see [`retrieval/examples/python/metadata_filtering.py`](https://github.com/usemoss/moss/blob/main/retrieval/examples/python/metadata_filtering.py).

### Load documents from JSON, text and markdown

`create_index`, `add_docs` and `SessionIndex.add_docs` take documents as `DocumentInfo` objects, dicts (or any `collections.abc.Mapping`) with the same fields, JSON text, or file paths:

```python
from pathlib import Path

await client.create_index("faqs", '[{"id": "1", "text": "Track your order in your account."}]')
await client.create_index("faqs-jsonl", Path("faqs.jsonl"))  # one JSON object per line
await client.add_docs("faqs", [{"id": "2", "text": "30-day returns.", "metadata": {"days": 30}}])
await client.create_index("handbook", [Path("docs/handbook.md"), Path("docs/faq.txt")])
```

- Each JSON object uses the `DocumentInfo` fields: `id`, `text`, and optional `metadata`, `embedding` and `payload`. Integer ids and number or boolean metadata values become strings. `$gt` and `$lt` filters still compare plain decimals as numbers; `$eq` and `$in` compare the stored string exactly, so store numbers you filter by equality as integers or strings (for example `30` or `"30"`, not `30.0`). Booleans are stored as `"true"` and `"false"`, so filter them with those strings (for example `{"$eq": "true"}`), not with Python `True`.
- `.txt`, `.md` and `.markdown` files are chunked natively so long files stay fully searchable. Chunk ids are `{path}#{n}` and each chunk's metadata has `parentId`. Markdown chunks start with their heading path, such as `Returns > Refunds`. Pass relative paths for stable ids. Use `create_index_from_files` for PDF and DOCX.
- Front matter at the top of a markdown file, from a first `---` line (not followed by a blank line) through the next `---` or `...` line outside a code fence, is not indexed, and markdown sections with no letters or digits, such as a lone `---` rule, produce no chunk.
- Pass `chunker=` to split text yourself. It runs on a worker thread for every document, files included, and must be synchronous:

```python
await client.create_index("kb", Path("notes.md"), chunker=lambda text: text.split("\n---\n"))
```

- `chunking=Chunking(...)` tunes the native chunker within bounds sized for the embedding model's input limit (about 512 tokens of English), with the names and limits of `ParseOptions`: `chunk_size` 200 to 2000 characters (default 1200), `chunk_overlap` 0 to half of `chunk_size` (default 200, capped at half of `chunk_size`), `mode="pages"` (packed sentences, default) or `"sentences"` (one sentence per chunk, no overlap), and `markdown_header_depth` 1 to 6 (deepest heading that starts a section, default 6). Out-of-range values raise `InvalidArgumentError`. With `chunking=`, `DocumentInfo`, dict and JSON input is chunked too. Pass `chunker` or `chunking`, not both:

```python
from moss import Chunking

await client.create_index("kb", Path("notes.md"), chunking=Chunking(chunk_size=800, chunk_overlap=100))
```

- Chunks from your own `chunker` may have at most 2,000 characters (about 512 tokens of English, the embedding model's input limit); a longer one raises `InvalidArgumentError` naming the document.
- Re-ingesting a file that now has fewer chunks leaves its old higher-numbered chunks in the index; remove them with `delete_docs`.
- A document's `payload` is copied onto every chunk, so its size is multiplied by the chunk count.
- There is no client-side batching. `create_index` uploads one blob and `add_docs` sends one request body, and the service can reject a very large one, which surfaces as `InvalidArgumentError`. As a guide, a 5 MB markdown file becomes about 5,000 chunks and about 6 MB of request body.
- Native chunking is tuned for English. A word longer than `chunk_size`, such as a long URL, is split into `chunk_size` pieces, so no text is dropped. Sentence ends are only `.`, `!` and `?`, and text in scripts without spaces, such as Chinese or Japanese, is split by length only; at the default `chunk_size` of 1200, a chunk of it exceeds the embedding model's 512-token limit, so pass a smaller `chunk_size` for such text.

## 🧠 Providing custom embeddings

Already using your own embedding model? Supply vectors directly when managing
indexes and queries:

```python
import asyncio

from moss import DocumentInfo, MossClient, QueryOptions


def my_embedding_model(text: str) -> list[float]:
    """Placeholder for your custom embedding generator."""
    ...


async def main() -> None:
    client = MossClient("your-project-id", "your-project-key")

    documents = [
        DocumentInfo(
            id="doc-1",
            text="Attach a caller-provided embedding.",
            embedding=my_embedding_model("doc-1"),
        ),
        DocumentInfo(
            id="doc-2",
            text="Fallback to the built-in model when the field is omitted.",
            embedding=my_embedding_model("doc-2"),
        ),
    ]

    await client.create_index("custom-embeddings", documents)  # Defaults to moss-minilm
    await client.load_index("custom-embeddings")

    results = await client.query(
        "custom-embeddings",
        "<query text>",
        QueryOptions(embedding=my_embedding_model("<query text>"), top_k=10),
    )

    print(results.docs[0].id, results.docs[0].score)


asyncio.run(main())
```

Leaving the model argument undefined defaults to `moss-minilm`.
Pass `QueryOptions` to reuse your own embeddings or to override `top_k` on a per-query basis.

> **Normalize your vectors.** Moss does not normalize caller-provided embeddings, so
> rankings match cosine similarity only when document and query vectors are unit
> length (L2-normalized). Hosted embedding APIs such as OpenAI return normalized
> vectors already; local models often do not. Un-normalized vectors still return
> results, but the order can differ from what you would compute with cosine similarity.

## Inference

`MossInference` answers with facts from your Moss indexes, and runs [browser tasks](#browser-tasks). It is async, and its `responses.create` takes the arguments of OpenAI's Responses API, plus an optional `indexes` list of the indexes to search. Responses and events have OpenAI's field names and attribute access, such as `response.output_text` and `event.delta`, but they are dataclasses, not OpenAI's types, and each keeps the decoded JSON in `raw`.

```python
from moss import MossInference

async with MossInference("your-project-id", "your-project-key") as client:
    stream = await client.responses.create(
        input="Do you ship to Canada?",
        indexes=["faq"],
        stream=True,
    )
    async with stream:
        async for event in stream:
            if event.type == "response.output_text.delta":
                print(event.delta, end="", flush=True)
```

Without `stream=True` the call returns one `Response`:

```python
async with MossInference("your-project-id", "your-project-key") as client:
    response = await client.responses.create(
        instructions="Answer in one sentence.",
        input="Do you ship to Canada?",
        indexes=["faq"],
    )
    print(response.output_text)
```

With `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` set, `from moss import inference` gives the same call on a client built from them: `await inference.responses.create(input="Hi")`.

`model` is `"moss"`, the Moss model, unless you pass another. `api_key` is optional: your own OpenAI, Anthropic or Google key, for a vendor model such as `gpt-4o-mini`. `moss` ignores it, and a vendor model without one is refused. Set it on the client, or pass it to `create` for one call, where it replaces the client's:

```python
async with MossInference(
    "your-project-id", "your-project-key", api_key="your-openai-key"
) as client:
    response = await client.responses.create(
        model="gpt-4o-mini", input="Do you ship to Canada?", indexes=["faq"]
    )
```

- `input` is a string, or the conversation so far as a list of items: OpenAI input item dicts, such as `{"role": "user", "content": "Hi"}`, and the `output` items of earlier responses. Moss stores nothing, so send the whole conversation each time. `store` is ignored, and `previous_response_id`, `background`, `include` and OpenAI's built-in tools, such as `web_search`, are refused with `invalid_request_error` and the code `unsupported_parameter`.
- `api_key` is sent as the `X-Moss-Provider-Key` header, never in the body or an error message, and an empty one is an error.
- A client checks its credentials, provider key, headers and timeouts when you build it. It keeps one connection pool, for the event loop it last ran in, until `close()` or the end of `async with`. A call in another loop drops that pool without closing it, so open and close a client in the loop that uses it.
- Other OpenAI arguments, such as `temperature`, `text={"format": ...}` for structured output or `reasoning={"effort": "low"}`, reach the gateway unchanged.
- Moss searches the indexes a call names in `indexes`, else those in an `X-Moss-Indexes` header, else none, and `indexes=[]` or `retrieve=False` skips the search. `default_headers` go with every call and `extra_headers` with one. Neither can set `Host`, `Content-Length` or `Transfer-Encoding`.
- `timeout` limits a whole call, stream included, and `idle_timeout` limits the wait for the response and each pause in it. Both are in seconds, and 0 or less turns one off. On the client, `timeout` is off by default and `idle_timeout` is 120, also when you pass `None`. `create` can change either for one call, where `None` keeps the client's.
- Moss can answer an identical request from its reply cache; `cache=False` always asks the model.
- `max_retries`, 2 by default, on the client or for one call, sends a call again after a connection failure or a `408`, `409`, `429` or `5xx`, waiting its `Retry-After` when it is 60 s or less, else 0.5 s doubled each time, within `timeout`. 0 turns it off.
- A stream ends after `response.completed`, or `response.incomplete` for a response cut by `max_output_tokens`, whose `status` is then `incomplete`. Leaving a stream early, with `break` or `aclose()`, closes the connection and stops the model. A cancelled task does the same and raises `CancelledError`.
- Failures raise `inference.InferenceError` with `status`, `type` (such as `authentication_error`, `rate_limit_error`, `model_error`, `timeout`, `connection_error` or `incomplete_stream`) and `message`. A `response.failed` event raises it too. Once the service has answered, `request_id` holds its `X-Moss-Request-Id`, `code` its error code, such as `rate_limit_exceeded`, and `retry_after` the seconds an error response asks you to wait in `Retry-After`. Each is `None` when absent, and a stream and a `Response` have a `request_id` too. A redirect is an error too, so your credentials never reach another URL.
- Calls go to `https://inference.moss.dev/v1`. To call another gateway, set `MOSS_INFERENCE_URL` to its base URL, such as `https://gateway.example.com/v1`, and `/responses` goes after it. A client reads the variable when you build it, and raises `InferenceError` for a value that is not an `http` or `https` URL with a host and no user info, query or fragment.

### Tool calls

`tools`, `tool_choice` and `parallel_tool_calls` go to the model as you pass them. A function tool is flat, as in OpenAI's Responses API. Each call comes as a `ResponseFunctionToolCall` item of `output`. Put the items back into `input` as they are, then one `function_call_output` item for each call. An item keeps every field the model sent, such as the thought signature Gemini needs in the next turn, and goes back as its `raw`. On a stream, `await stream.get_final_response()` reads the rest and gives the whole response. If the stream was closed before its end, it fails with `incomplete_stream`, so it never returns part of a response.

```python
import json

from moss.inference import ResponseFunctionToolCall

tools = [{
    "type": "function",
    "name": "lookup_order",
    "parameters": {"type": "object", "properties": {"id": {"type": "string"}}},
}]
items = [{"role": "user", "content": "Where is order A1?"}]
async with MossInference("your-project-id", "your-project-key") as client:
    while True:
        stream = await client.responses.create(input=items, tools=tools, stream=True)
        async for event in stream:
            if event.type == "response.output_text.delta":
                print(event.delta, end="")
        response = await stream.get_final_response()
        items += response.output
        calls = [i for i in response.output if isinstance(i, ResponseFunctionToolCall)]
        if not calls:
            break
        for call in calls:
            output = lookup_order(**json.loads(call.arguments))
            items.append({"type": "function_call_output", "call_id": call.call_id, "output": output})
```

### MCP servers

An `McpServer` in `tools` lets the model call that server's tools. Moss runs them during the response, and each call comes as an `McpCall` item, in `response.output_item.added` when it starts and `response.output_item.done` when it ends:

```python
from moss.inference import McpCall, McpServer

crm = McpServer(
    server_label="crm",
    server_url="https://mcp.example.com/mcp",
    headers={"Authorization": "Bearer your-crm-token"},
    allowed_tools=["lookup_order"],
)
async with MossInference("your-project-id", "your-project-key") as client:
    stream = await client.responses.create(
        input="Where is order A1?", tools=[crm], stream=True
    )
    async with stream:
        async for event in stream:
            if event.type == "response.output_item.done" and isinstance(event.item, McpCall):
                print(event.item.name, event.item.output)
            elif event.type == "response.output_text.delta":
                print(event.delta, end="")
```

An `McpCall` has the `server_label`, `name` and `arguments` of the call, and once it ended its `status`, `output` or `error`, and `duration_ms`. Without `stream=True`, the same items are in `response.output`, in order. Sent back in `input` with the rest of `output`, they give the model the earlier tool results. Neither `server_url` nor `headers` show in the repr of an `McpServer`.

| `status` | `type` | `code` | When |
| --- | --- | --- | --- |
| 403 | `permission_error` | `mcp_not_enabled` | MCP is switched off on the gateway |
| 429 | `capacity` | `mcp_loops_busy` | The gateway is busy; retry after `retry_after` |
| 400, 424 | `mcp_error` | `mcp_server_error` | The URL was refused, or the server failed to connect or list its tools |
| 400 | `invalid_request_error` | (none) | A bad `tools` entry, or a `server_label` or tool name used twice |

Once an MCP call has arrived, every `InferenceError` of that request has the code `failed_after_tool_call`: a tool may have changed data already, so do not replay the request blindly. A request you cancel or time out yourself after a call, such as with `asyncio.timeout`, may also have changed data. A stream that fails after it started is never retried.

### Browser tasks

`client.tasks` gives an agent a goal to reach in a browser, within time and dollar limits. `run` creates the task and returns once it is `completed`, `failed` or `cancelled`:

```python
from typing import TypedDict

from moss import MossInference
from moss.inference import Task


class Flight(TypedDict):
    airline: str
    price: float


async with MossInference("your-project-id", "your-project-key") as client:
    done: Task[Flight] = await client.tasks.run(
        goal="Find the cheapest nonstop flight from SFO to JFK next Friday.",
        environment={"type": "browser", "start_url": "https://www.google.com/travel/flights"},
        output_schema={
            "type": "object",
            "properties": {"airline": {"type": "string"}, "price": {"type": "number"}},
            "required": ["airline", "price"],
        },
        limits={"max_runtime_seconds": 360, "max_cost_usd": 0.25},
        timeout=600,
    )
    if done.status == "completed" and done.result and done.result.output:
        print(done.result.output["price"], done.verification, done.usage)
    else:
        print(done.status, done.error)
```

A task runs for minutes. To keep its id first, `create` returns the `queued` task at once, and `wait` polls it until it ends: `task = await client.tasks.create(...)`, then `await client.tasks.wait(task.id)`.

`MossInferenceSync` makes the same `tasks` calls without an event loop, and each returns its result. It takes the arguments of `MossInference`, and runs the calls on an event loop in a daemon thread of its own, which `close()` or the end of `with` stops after it cancels the calls under way, and which never holds up the interpreter's exit:

```python
from moss import MossInferenceSync

with MossInferenceSync("your-project-id", "your-project-key") as client:
    done = client.tasks.run(goal="Find the opening hours of the city library.", environment={"type": "browser"})
    for file in client.tasks.files.list(done.id).data:
        content = client.tasks.files.content(done.id, file.path)
        print(file.path, content.content_type, len(content.data))
```

- Only the arguments you pass are sent. The gateway picks the `model`, `effort` and limits you leave out, and refuses a field it does not know. `model` is a name of the Moss catalog, sent as is, and `extra_body` adds body fields.
- With `output_schema` the gateway checks the answer, and `verification.passed` is `False`, with `problems`, when it does not match. `result` comes back either way. `Task[T]` types `result.output` as `T`, such as a `TypedDict`, and the SDK does not check it.
- `usage` holds the model calls, tokens and `cost_usd`, and its `raw` every field the gateway sent, such as `browser_minutes`. A task's `raw` is the whole task as it came.
- `run` and `wait` return a `failed` task too, so read `status` and `error`. Their `timeout` limits the wait, in seconds, and is off by default. Past it, they raise `InferenceError` with type `timeout` and the task goes on, so wait again or cancel it. They poll every `poll_interval` seconds, 2 by default. `run` checks both before it creates the task. Once the task exists, their errors carry its `task_id`, so a task that `run` created can still be read or cancelled.
- `cancel` stops a queued task at once. A running task comes back with `cancel_requested=True` and ends `cancelled` soon after.
- `trace` returns the agent's step-by-step record once `trace_available` is true, and raises `not_found_error` before. `files.list` lists the screenshots and output files once the task ends, and `files.content` returns a `TaskFileContent` with the bytes in `data` and the `content_type`. The SDK never opens or renders a file. The gateway removes the trace and files at the task's `files_expire_at`, 7 days after it ends.
- Each call takes `timeout`, `idle_timeout`, `max_retries` and `extra_headers`, as `responses.create` does. `create` and `run` also take `api_key`, and send only that call's key as `X-Moss-Provider-Key`, for the task's model calls; see the pricing docs. Tasks never use the client's `api_key`, and the other calls never send a key. All of them retry as `responses.create` does. `create` sends an `Idempotency-Key`, a new one each call or the one in that call's `extra_headers`, and the same one on every retry. The gateway answers a repeated key with the same body, within 24 hours, with the task it created, so a retried create never starts a second task. To retry a create yourself, pass your own key. A key in `default_headers` is not used.
- With `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` set, `inference.tasks` makes the same calls on a client built from them.

| `status` | `type` | `code` | When |
| --- | --- | --- | --- |
| 400 | `invalid_request_error` | `invalid_request_error` | A field or value the gateway refuses |
| 400 | `invalid_request_error` | `model_not_found` | A model the gateway does not serve |
| 403 | `permission_error` | `tasks_not_enabled` | Tasks are not enabled for the project |
| 404 | `not_found_error` | `not_found_error` | No such task in the project, no trace yet, or no such file |
| 429 | `rate_limit_error` | `too_many_queued_tasks` | Too many queued tasks; retry after `retry_after` |
| 409 | `invalid_request_error` | `task_not_finished` | The files of a task that has not ended |
| 410 | `invalid_request_error` | `files_expired` | The trace or files after `files_expire_at` |
| 422 | `invalid_request_error` | `idempotency_key_reused` | A create's key was sent before with another body |
| 503 | `server_error` | `server_error` | Tasks are not enabled on the gateway |
| 503 | `server_error` | `tasks_unavailable` | Tasks cannot run now; a create retries after `retry_after` |

## Telemetry

The SDK always sends usage telemetry to the Moss cloud, and there is no option
to turn it off. It sends event types, your project id, index names, query and
document counts, query latencies, SDK and model versions, and a device id, which
is a random UUID stored on the device. Telemetry never includes query text,
document text, metadata, embeddings or file paths. Document text and embeddings
leave the device only when you create, add to or push an index in the cloud.

See [Telemetry](https://docs.moss.dev/docs/reference/telemetry) for every field and when it is sent.

## 📄 License

This package is licensed under the [PolyForm Shield License 1.0.0](./LICENSE.txt).

- ✅ Free for any use, including production and commercial use.
- ❌ Not permitted: providing a product that competes with Moss.
- 📩 For commercial licenses, contact: <contact@usemoss.dev>

## 📬 Contact

For support, commercial licensing, or partnership inquiries, contact us: [contact@usemoss.dev](mailto:contact@usemoss.dev)
