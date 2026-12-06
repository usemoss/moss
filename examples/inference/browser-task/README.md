# Browser task

Creates a task with `POST /v1/tasks`: an agent opens https://example.com in a cloud browser and returns the page's main heading. The script polls `GET /v1/tasks/{id}` until the task ends, then prints the status, duration, cost and answer. It exits non-zero if the task does not complete.

The task runs on `moss-fast`, the cheapest task model, with `max_cost_usd` 0.25 and `max_runtime_seconds` 300.

Needs `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` ([setup](../README.md#prerequisites)) and [uv](https://docs.astral.sh/uv/). It needs credits; a task is billed even if it fails or is cancelled.

```bash
uv run main.py
```

```text
task:     task_22053a67074f4c4d9f30e401d45e20ce
status:   completed
duration: 24s
cost:     $0.0061
result:   Example Domain
```

The id, duration and cost differ on each run.

## Cancel a task

```bash
curl -X POST https://inference.moss.dev/v1/tasks/$TASK_ID/cancel -H "Authorization: Bearer $MOSS_PROJECT_ID:$MOSS_PROJECT_KEY"
```

A queued task is cancelled at once. A running task ends `cancelled` soon after.

More in the [Tasks docs](https://docs.moss.dev/docs/inference/tasks).
