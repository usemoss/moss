# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=1.66", "httpx[http2]"]
# ///
import csv
import json
import os
import re
import sys
import time
from pathlib import Path

import httpx
from openai import OpenAI, OpenAIError

# moss/fastlane-1 prices as of 2026-12-06. Check https://docs.moss.dev/docs/inference/pricing
INPUT_USD_PER_1M = 0.25
OUTPUT_USD_PER_1M = 1.75
RETRIEVAL_USD_PER_1K = 0.50

MODEL = "moss/fastlane-1"
INDEX = "moss-inference-demo-faq"
TRIALS = 3
INSTRUCTIONS = (
    "You are the support agent for Acme. Answer only from the facts provided. "
    "If they do not contain the answer, say you don't have that information."
)
ABSTAIN = re.compile(
    r"(?:do(?:n[’']t| not)|does(?:n[’']t| not)) (?:have|know|contain|include|mention)"
    r"|(?:no|not have|not have any|without) (?:that |any |the )?information"
    r"|not (?:provided|mentioned|covered|specified|available|sure)"
    r"|(?:unable|cannot|can[’']t) (?:to )?(?:find|answer|confirm|provide)",
    re.IGNORECASE,
)
HERE = Path(__file__).parent

project_id = os.environ.get("MOSS_PROJECT_ID")
project_key = os.environ.get("MOSS_PROJECT_KEY")
if not project_id or not project_key:
    sys.exit("Set MOSS_PROJECT_ID and MOSS_PROJECT_KEY")

grounded = "--no-index" not in sys.argv
headers = {"X-Moss-Cache": "off"}
if grounded:
    headers["X-Moss-Indexes"] = INDEX

# HTTP/2 keeps one connection open across streamed requests; over HTTP/1.1 each one would pay a new TLS handshake
client = OpenAI(
    base_url="https://inference.moss.dev/v1",
    api_key=f"{project_id}:{project_key}",
    default_headers=headers,
    http_client=httpx.Client(http2=True),
)
questions = [json.loads(line) for line in (HERE / "questions.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]


def ask(question):
    start = time.perf_counter()
    ttft, text, usage = None, "", None
    stream = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "system", "content": INSTRUCTIONS}, {"role": "user", "content": question}],
        stream=True,
        stream_options={"include_usage": True},
    )
    for chunk in stream:
        if chunk.usage:
            usage = chunk.usage
        delta = chunk.choices[0].delta.content if chunk.choices else None
        if delta:
            if ttft is None and delta.strip():
                ttft = time.perf_counter() - start
            text += delta
    return text.strip(), ttft, time.perf_counter() - start, usage


def grade(item, answer):
    abstained = bool(ABSTAIN.search(answer))
    if item.get("expected_abstain"):
        return "correct-abstain" if abstained else "incorrect"
    if any(re.search(pattern, answer, re.IGNORECASE) for pattern in item["expected"]):
        return "correct"
    return "wrong-abstain" if abstained else "incorrect"


def percentile(values, p):
    ordered = sorted(values)
    return ordered[max(0, -(-len(ordered) * p // 100) - 1)] if ordered else None


try:
    ask(questions[0]["question"])
except OpenAIError as error:
    sys.exit(f"Warm-up request failed: {error}")

rows = []
for item in questions:
    for trial in range(1, TRIALS + 1):
        row = {"question": item["question"], "trial": trial}
        try:
            answer, ttft, total, usage = ask(item["question"])
            if ttft is None or usage is None:
                raise ValueError("empty reply")
            cost = (usage.prompt_tokens * INPUT_USD_PER_1M + usage.completion_tokens * OUTPUT_USD_PER_1M) / 1e6
            if grounded:
                cost += RETRIEVAL_USD_PER_1K / 1000
            row |= {
                "grade": grade(item, answer),
                "ttft_ms": round(ttft * 1000),
                "total_ms": round(total * 1000),
                "input_tokens": usage.prompt_tokens,
                "output_tokens": usage.completion_tokens,
                "cost_usd": round(cost, 8),
                "answer": answer,
            }
        except (OpenAIError, ValueError) as error:
            row |= {"grade": "error", "answer": str(error)}
        rows.append(row)
        print(f"{row['grade']:<16}{row.get('ttft_ms', '-'):>6} ms  {item['question']}")

counts = {g: sum(r["grade"] == g for r in rows) for g in ("correct", "incorrect", "correct-abstain", "wrong-abstain", "error")}
right = counts["correct"] + counts["correct-abstain"]
cost = sum(r.get("cost_usd", 0) for r in rows)
ttfts = [r["ttft_ms"] for r in rows if "ttft_ms" in r]
totals = [r["total_ms"] for r in rows if "total_ms" in r]
summary = {
    "model": MODEL,
    "index": INDEX if grounded else None,
    "requests": len(rows),
    "grades": counts,
    "accuracy": round(right / len(rows), 3),
    "ttft_ms": {"p50": percentile(ttfts, 50), "p95": percentile(ttfts, 95)},
    "total_ms": {"p50": percentile(totals, 50), "p95": percentile(totals, 95)},
    "input_tokens": sum(r.get("input_tokens", 0) for r in rows),
    "output_tokens": sum(r.get("output_tokens", 0) for r in rows),
    "cost_usd": round(cost, 6),
    "cost_per_correct_usd": round(cost / right, 6) if right else None,
}

results = HERE / "results"
results.mkdir(exist_ok=True)
path = results / ("grounded.csv" if grounded else "no-index.csv")
with open(path, "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["question", "trial", "grade", "ttft_ms", "total_ms", "input_tokens", "output_tokens", "cost_usd", "answer"])
    writer.writeheader()
    writer.writerows(rows)

print()
print(json.dumps(summary, indent=2))
print(f"\nWrote results/{path.name}")
