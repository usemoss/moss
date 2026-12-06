# Quickstart

Sends one request to Moss Inference and prints the reply. No index is involved, so the answer comes from the model alone.

Needs `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` ([setup](../README.md#prerequisites)) and `curl`, [uv](https://docs.astral.sh/uv/) or Node 22+.

## Run

```bash
./curl.sh                  # raw Response JSON

uv run first_response.py   # OpenAI SDK, Python
uv run stream.py

npm install                # OpenAI SDK, Node
node first_response.mjs
node stream.mjs
```

## Expected output

The wording varies. The Python and Node scripts print the reply text, the `stream` ones as it arrives:

```text
Thank you for reaching out to Acme, and how can we assist you today?
```

`curl.sh` prints the JSON (trimmed here), with the text in `output[0].content[0].text`. The token counts differ when the reply comes from the reply cache:

```json
{"id":"resp_329a...","object":"response","status":"completed","model":"moss/fastlane-1","output":[{"type":"message","role":"assistant","content":[{"type":"output_text","text":"Thank you for reaching out to Acme, and how can we assist you today?"}]}],"usage":{"total_tokens":147,"input_tokens":129,"output_tokens":18}}
```

On an error every script exits non-zero. With a wrong key:

```text
Request failed: Error code: 401 - The project credentials were rejected
```

Next: [grounded-answer](../grounded-answer) answers from your own documents.
