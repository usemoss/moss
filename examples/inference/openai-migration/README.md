# Move an OpenAI app to Moss Inference

Moss Inference speaks the OpenAI API. An app on the OpenAI SDK changes the base URL, the key and the model. Optionally it names the Moss indexes to search before the model answers.

## The diff

Python:

```diff
 from openai import OpenAI

-client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
+client = OpenAI(
+    base_url="https://inference.moss.dev/v1",
+    api_key=f"{os.environ['MOSS_PROJECT_ID']}:{os.environ['MOSS_PROJECT_KEY']}",
+    default_headers={"X-Moss-Indexes": "moss-inference-demo-faq"},  # optional
+)
```

Node:

```diff
 import OpenAI from 'openai'

-const client = new OpenAI({ apiKey: process.env.OPENAI_API_KEY })
+const client = new OpenAI({
+  baseURL: 'https://inference.moss.dev/v1',
+  apiKey: `${process.env.MOSS_PROJECT_ID}:${process.env.MOSS_PROJECT_KEY}`,
+  defaultHeaders: { 'X-Moss-Indexes': 'moss-inference-demo-faq' }, // optional
+})
```

The project id and key come from the [API keys page](https://portal.usemoss.dev/dashboard/settings/api-keys). The index is the one [grounded-answer](../grounded-answer) creates; the header can also be set per request. In each call, set `model` to `moss/fastlane-1` or an id from `GET /v1/models`.

## Responses

Recommended for new code. Streaming works as with OpenAI. Responses are stateless, so where the app passed `previous_response_id`, send the whole conversation in `input`:

```python
history = [{"role": "user", "content": "How long does delivery to Canada take?"}]
first = client.responses.create(model="moss/fastlane-1", input=history)

history += first.output
history.append({"role": "user", "content": "And to the US?"})
second = client.responses.create(model="moss/fastlane-1", input=history)
```

Runnable Responses scripts are in [quickstart](../quickstart).

## Chat Completions

Existing Chat Completions code keeps working, JSON or streaming. The last chunk of a stream has empty `choices` and carries `usage`, so check `choices` before reading `choices[0]`:

```diff
 for chunk in stream:
-    print(chunk.choices[0].delta.content or "", end="")
+    if chunk.choices:
+        print(chunk.choices[0].delta.content or "", end="")
```

[`chat_completions.py`](chat_completions.py) streams one reply this way:

```bash
uv run chat_completions.py
```

```text
Thank you for reaching out to Acme, and how can we assist you today?
```

## What is not supported

A refused field returns `400` with `code: unsupported_parameter` and a message that names it.

- Stored responses: `store` is ignored, `previous_response_id` and `conversation` are refused.
- OpenAI built-in tools such as `web_search`, `file_search` and `code_interpreter`. Supported tool types are `function`, `mcp` and `moss_search`.
- File, audio and `file_id` image inputs. `moss/fastlane-1` reads text only.
- OpenAI endpoints other than `/v1/responses`, `/v1/chat/completions` and `/v1/models`.

Full list: https://docs.moss.dev/docs/inference/openai-compatibility
