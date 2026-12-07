# Quickstart

Sends one request to Moss Inference and prints the reply. No index is involved, so the answer comes from the model alone.

Needs `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` ([setup](../README.md#prerequisites)) and `curl`, [uv](https://docs.astral.sh/uv/) or Node 22+.

## Run

```bash
./curl.sh                  # raw Response JSON

uv run first_response.py   # Moss SDK, Python
uv run stream.py

npm install                # Moss SDK, Node
node first_response.mjs
node stream.mjs
```

## Expected output

`first_response.py` and `first_response.mjs` print the reply text:

```text
ready
```

The `stream` scripts print a one-sentence greeting as it arrives; the wording varies.

`curl.sh` prints the JSON (trimmed here), with the text in `output[0].content[0].text`. The token counts differ when the reply comes from the reply cache:

```json
{"id":"resp_6cfe...","object":"response","status":"completed","model":"moss/fastlane-1","output":[{"type":"message","role":"assistant","content":[{"type":"output_text","text":"ready"}]}],"usage":{"total_tokens":94,"input_tokens":92,"output_tokens":2}}
```

On an error every script exits non-zero. With a wrong key:

```text
Request failed: The project credentials were rejected
```

To use the OpenAI SDK instead, see [openai-migration](../openai-migration).

Next: [grounded-answer](../grounded-answer) answers from your own documents.
