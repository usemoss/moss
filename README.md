<!-- markdownlint-disable MD033 MD041 -->

<div align="center">

<img src="assets/moss-banner.svg" alt="Moss: the infrastructure for agents that think, remember, and act." width="1200" />

<br /><br />

[![License](https://img.shields.io/badge/License-BSD_2--Clause_%2B_PolyForm_Shield-orange.svg)](#license)
[![PyPI](https://img.shields.io/pypi/v/moss?color=deepgreen)](https://pypi.org/project/moss/)
[![PyPI downloads](https://static.pepy.tech/personalized-badge/moss?period=total&units=international_system&left_color=grey&right_color=blue&left_text=pypi+downloads)](https://pepy.tech/project/moss)
[![npm](https://img.shields.io/npm/v/@moss-js/moss?color=deepgreen)](https://www.npmjs.com/package/@moss-js/moss)
[![npm downloads](https://img.shields.io/npm/dt/@moss-js/moss?label=npm+downloads&color=blue)](https://www.npmjs.com/package/@moss-js/moss)
[![Discord](https://img.shields.io/discord/1433962929526542346?logo=discord&logoColor=white&label=Discord&color=7B2FBE)](https://moss.link/discord)

[Website](https://moss.dev) · [Docs](https://docs.moss.dev) · [Discord](https://moss.link/discord) · [Blog](https://moss.dev/blog)

</div>

---

# Moss Inference

Low-latency LLM inference with built-in retrieval for real-time and long-running agents.

[Get project credentials](https://portal.usemoss.dev/auth/sign-up) · [Run the quickstart](#first-response) · [Benchmarks](#benchmarks) · [Use an existing OpenAI client](examples/inference/openai-migration/) · [Pricing](https://docs.moss.dev/docs/inference/pricing)

## First response

[Sign up](https://portal.usemoss.dev/auth/sign-up), then copy the project id and key from the [API keys page](https://portal.usemoss.dev/dashboard/settings/api-keys). Calls are billed against the project's credits; see [pricing](https://docs.moss.dev/docs/inference/pricing).

```bash
export MOSS_PROJECT_ID="your-project-id"
export MOSS_PROJECT_KEY="your-project-key"

curl --fail-with-body -sS https://inference.moss.dev/v1/responses \
  -H "Authorization: Bearer ${MOSS_PROJECT_ID}:${MOSS_PROJECT_KEY}" \
  -H "Content-Type: application/json" \
  -d '{"model":"moss/fastlane-1","input":"Reply with the word ready."}'
```

The response, trimmed. The token counts differ when the reply comes from the reply cache:

```json
{"id":"resp_6cfe...","object":"response","status":"completed","model":"moss/fastlane-1","output":[{"type":"message","role":"assistant","content":[{"type":"output_text","text":"ready"}]}],"usage":{"total_tokens":94,"input_tokens":92,"output_tokens":2}}
```

The same request with the Moss SDK, which reads the two variables above.

Python (`pip install moss`):

```python
import asyncio
from moss import inference

response = asyncio.run(inference.responses.create(
    model="moss/fastlane-1",
    input="Reply with the word ready.",
))
print(response.output_text)
```

Node (`npm install @moss-js/moss`):

```js
import { inference } from '@moss-js/moss'

const response = await inference.responses.create({
  model: 'moss/fastlane-1',
  input: 'Reply with the word ready.',
})
console.log(response.output_text)
```

Runnable versions, with streaming, are in [`examples/inference/quickstart/`](examples/inference/quickstart/). Already using the OpenAI SDK? [Keep it and change the base URL and key](examples/inference/openai-migration/).

## Benchmarks

`moss/fastlane-1` ranks first of 31 models on [CALLM](https://research.getbluejay.ai/benchmarks/callm/leaderboard), the Conversational AI LLM Bench from Bluejay Labs. Each model runs every agent of a phone front desk in healthcare, legal and customer support. A simulated caller pursues a task over a simulated phone line, and a deterministic verifier checks the tool calls, the handoffs and the final database state.

The top five of the cross-industry leaderboard, from runs made on December 1, 2026:

| Model | pass^5 | pass@1 | Latency | Cost per hour |
|-------|--------|--------|---------|---------------|
| **fastlane-1** (Moss) | **64.5%** | **78.1%** | 242 ms | $0.117 |
| Tell-1 (Retell AI) | 53.9% | 70.4% | 358 ms | N/A |
| Claude Haiku 5.5 (Anthropic) | 53.3% | 73.5% | 1.06 s | $0.202 |
| DeepSeek V4.1 Flash (DeepSeek) | 48.9% | 72.5% | 168 ms | $0.029 |
| Inkling 2 Mini (Thinking Machines) | 43.9% | 68.3% | 428 ms | $0.132 |

- **pass^5** is the share of tasks a model passes on all five attempts. The leaderboard ranks by it.
- **pass@1** is the share of calls that pass, over five attempts at each of 180 tasks.
- **Latency** is the median time to the first token of each model request. Tell-1's is the full round trip, because it does not stream through the API that CALLM called.
- **Cost per hour** is the list token price of an hour of calls. Tell-1 has no published price.

The [methodology](https://research.getbluejay.ai/benchmarks/callm/methodology) has the setup and its limits. To measure on your own questions, run the [eval recipe](examples/inference/eval/).

## Ground it in your data

Name a Moss index in `indexes` and the gateway searches it before the model answers. First create the demo index, a small shipping FAQ (needs [uv](https://docs.astral.sh/uv/)):

```bash
cd examples/inference/grounded-answer
uv run seed.py
```

Then ask:

```python
import asyncio
from moss import inference

response = asyncio.run(inference.responses.create(
    model="moss/fastlane-1",
    instructions="You are the support agent for Acme. Answer only from the facts provided. "
    "If they do not contain the answer, say you don't have that information.",
    input="How long does delivery to Canada take?",
    indexes=["moss-inference-demo-faq"],
))
print(response.output_text)
```

```text
Standard delivery to Canada takes 5–7 business days.
```

A question the FAQ does not cover, such as "Do you offer gift wrapping?", gets "I don’t have that information." The [grounded-answer](examples/inference/grounded-answer/) recipe runs both, then changes a fact in the index and shows the answer change.

## Recipes

Each recipe in [`examples/inference/`](examples/inference/) has its own instructions. The ones with code show the run command and the expected output.

- **Start here:** [quickstart](examples/inference/quickstart/), [grounded-answer](examples/inference/grounded-answer/), [openai-migration](examples/inference/openai-migration/)
- **Agent frameworks:** [Vercel AI SDK](examples/inference/vercel-ai-sdk/), [LangChain](examples/inference/langchain/), [OpenAI Agents SDK](examples/inference/openai-agents/)
- **Voice agents:** [LiveKit](examples/inference/livekit/), [Pipecat](examples/inference/pipecat/), [Vapi](examples/inference/vapi/), [ElevenLabs](examples/inference/elevenlabs/), [Retell](examples/inference/retell/)
- **Browser tasks:** [browser-task](examples/inference/browser-task/) runs an agent in a cloud browser through `POST /v1/tasks`
- **Evaluation:** [eval](examples/inference/eval/) reports answer quality, latency and cost on your own questions

## Architecture

Moss Inference is a hosted API. This repo has the clients, examples and integrations, not the gateway or models.

![Your query goes to one platform, where Moss Inference runs a co-located LLM with retrieval, action tools, and embeddings or SLMs, and a response comes back](assets/moss-inference.svg)

1. **Send a request** with a Moss SDK or an OpenAI client.
2. **Moss searches your indexes**, if you name any, and adds what it finds to the prompt.
3. **The model answers** or calls your tools. `moss/fastlane-1` runs on the same machines as the search, which keeps latency low.

## More in this repository

- [`sdks/`](sdks/) has the SDK sources. The Python, JavaScript, Elixir and Swift SDKs include the Inference client.
- The SDKs can also search your indexes inside your own process, without Inference. That has [its own page](docs/retrieval.md), with benchmarks, framework integrations and example apps.

## Contributing

<div align="center">
  <img src="https://github.com/user-attachments/assets/80b9dd1c-661c-4201-a1b4-9d191afa8e6b" alt="We welcome contributions!" width="1200" />
</div>

Here's where the community can have the most impact:

- **Inference recipes** - a framework, voice platform or agent runtime that the [catalog](examples/inference/) doesn't cover yet
- **Examples and tutorials** - if you build something with Moss, we'd love to feature it
- **Search SDK bindings, integrations and connectors** - listed in the [roadmap](ROADMAP.md#search-sdk)

See our [Contributing Guide](CONTRIBUTING.md) for setup instructions and our [Roadmap](ROADMAP.md) for what's planned.

Check out issues labeled [`good first issue`](https://github.com/usemoss/moss/labels/good%20first%20issue) to get started.

## Contributors

[![Contributors](https://contrib.rocks/image?repo=usemoss/moss)](https://github.com/usemoss/moss/graphs/contributors)

## Community

- [Discord](https://moss.link/discord) — ask questions, share what you're building
- [GitHub Issues](https://github.com/usemoss/moss/issues) — bug reports and feature requests
- [Twitter](https://x.com/usemoss) — announcements and updates

## License

The SDKs that Moss releases sync into [`sdks/`](sdks/), Swift, JavaScript, Python and Elixir, are licensed under the [PolyForm Shield License 1.0.0](https://polyformproject.org/licenses/shield/1.0.0), as each folder's `LICENSE.txt` states. The Go SDK in `sdks/go`, and code already contributed under the BSD 2-Clause License, stay under it. Everything else in this repository is under the [BSD 2-Clause License](LICENSE), unless a folder's own `LICENSE` says otherwise.

The binaries attached to this repository's releases are not covered by its BSD license: `Moss.xcframework.zip`, which the `MossC` target of [`Package.swift`](Package.swift) downloads, the `libmoss` C SDK archives, which the Go SDK links, and the Android AAR. They are licensed under the PolyForm Shield License 1.0.0. Releases after `v0.15.0` (iOS), `c-sdk-v0.31.0` and `android-sdk-v0.31.0` carry the terms in each binary as `LICENSE.txt`, beside `LICENSE-THIRD-PARTY.txt`, the licenses of the third-party code it links. Earlier binaries have no `LICENSE.txt`.

The [licensing page](https://docs.moss.dev/docs/reference/licensing) of the documentation lists the terms of every Moss package and release binary.

---

<div align="center">
  <sub>Built by the team at <a href="https://moss.dev">Moss</a> · Backed by <a href="https://www.ycombinator.com">Y Combinator</a></sub>
</div>
