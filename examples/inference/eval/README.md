# Eval: accuracy, latency and cost on your own questions

Runs a labelled question set against Moss Inference and reports how often the answer is right, how often the model correctly says it does not know, time to first token, total latency and cost.

This is a starter kit for your own questions, not a benchmark. The demo set is small and easy, so expect every answer to be right here; replace it with your questions.

- `questions.jsonl` has 15 questions over the demo FAQ: 12 it answers and 3 it does not.
- `run_eval.py` sends each question 3 times as a streaming Chat Completions request with the reply cache off, after one uncounted warm-up request. It grades each reply as `correct`, `incorrect`, `correct-abstain` or `wrong-abstain`.

Needs `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` ([setup](../README.md#prerequisites)), the demo index (`uv run seed.py` in [grounded-answer](../grounded-answer)) and [uv](https://docs.astral.sh/uv/).

## Run

```bash
uv run run_eval.py
```

One line per request, then the summary. This run: from AWS us-east-1 on 2026-12-06, `moss/fastlane-1`, grounded with the reply cache off, 45 requests, one warm connection, sequential.

```text
correct             90 ms  How long does delivery to Canada take?
correct             96 ms  How long does delivery to Canada take?
...
correct-abstain     88 ms  Do you price match other stores?
correct-abstain     86 ms  Do you price match other stores?

{
  "model": "moss/fastlane-1",
  "index": "moss-inference-demo-faq",
  "requests": 45,
  "grades": {
    "correct": 36,
    "incorrect": 0,
    "correct-abstain": 9,
    "wrong-abstain": 0,
    "error": 0
  },
  "accuracy": 1.0,
  "ttft_ms": {
    "p50": 87,
    "p95": 102
  },
  "total_ms": {
    "p50": 157,
    "p95": 248
  },
  "input_tokens": 22707,
  "output_tokens": 702,
  "cost_usd": 0.029405,
  "cost_per_correct_usd": 0.000653
}

Wrote results/grounded.csv
```

`ttft_ms` is client time from sending the request to the first text delta, network included, so it depends on where you run it. `total_ms` is to the end of the stream. `results/` is git-ignored and has one row per request with the answer text.

## Without the index

`--no-index` drops the `X-Moss-Indexes` header, so the model sees no facts. The instructions tell it to answer only from the facts provided, so it abstains on every question:

```bash
uv run run_eval.py --no-index
```

| | grounded | `--no-index` |
| --- | --- | --- |
| correct | 36 | 0 |
| wrong-abstain | 0 | 36 |
| correct-abstain | 9 | 9 |
| accuracy | 1.0 | 0.2 |
| TTFT p50 / p95 | 87 / 102 ms | 74 / 159 ms |
| total p50 / p95 | 157 / 248 ms | 113 / 273 ms |
| input tokens | 22707 | 6810 |
| cost | $0.029405 | $0.002509 |

## Your own questions, index and model

- Questions: replace the lines in `questions.jsonl`. An answerable question has `expected`, a list of regular expressions; the reply is correct if any of them matches, case-insensitive. A question your documents do not answer has `"expected_abstain": true`.
- `MODEL`, `INDEX`, `INSTRUCTIONS` and `TRIALS` are constants at the top of `run_eval.py`.
- Prices: set the three price constants from the [pricing page](https://docs.moss.dev/docs/inference/pricing) for the model you run. Cost is input and output tokens at those prices plus one retrieval per request when an index is used. Cached input tokens are counted at the full input price, so the figure is an upper bound.

The sample is small and the grading is a regex check, not a judge. With 45 requests, p95 is close to the slowest few.
