# Grounded answer

Builds a small FAQ index, asks a question only the index can answer, then changes a document and sees the answer change.

- `seed.py` creates or updates the index `moss-inference-demo-faq` from [`../fixtures/faq.json`](../fixtures/faq.json) with the `moss` Python SDK. It is safe to run again and touches no other index.
- `ask.py` and `ask.mjs` use the OpenAI SDK and name the index in the `X-Moss-Indexes` header. Without that header the gateway does not search.

Needs `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` ([setup](../README.md#prerequisites)) and [uv](https://docs.astral.sh/uv/). Node 22+ only for `ask.mjs`.

## 1. Seed the index

```bash
uv run seed.py
```

```text
Creating moss-inference-demo-faq with 10 documents
moss-inference-demo-faq is ready: 10 documents, 9.7s
```

## 2. Ask

```bash
uv run ask.py
```

```text
Q: How long does delivery to Canada take?
A: Standard delivery to Canada takes 5–7 business days.

Q: Do you offer gift wrapping?
A: I don’t have that information.
```

The first answer comes from the `shipping-canada` document. Nothing in the FAQ covers gift wrapping, and the instructions tell the model to say so instead of guessing.

From Node: `npm install`, then `node ask.mjs`.

## 3. Change a fact and ask again

In `../fixtures/faq.json`, change the `shipping-canada` document from `5-7 business days` to `2-3 business days`, then seed and ask again. `--no-cache` sends `X-Moss-Cache: off`, so the answer is not a stored copy of the earlier one:

```bash
uv run seed.py
uv run ask.py --no-cache
```

```text
Q: How long does delivery to Canada take?
A: Standard delivery to Canada takes 2–3 business days.
```

The gateway can take up to a minute to pick up the change. If you still see `5–7`, wait and retry.

Change the fixture back and run `uv run seed.py` once more to reset the demo. Seeding does not remove documents you deleted from the fixture; delete the index in the portal to start clean.
