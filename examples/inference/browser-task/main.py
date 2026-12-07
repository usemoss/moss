# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx>=0.27"]
# ///
import os
import sys
import time

import httpx

project_id = os.environ.get("MOSS_PROJECT_ID")
project_key = os.environ.get("MOSS_PROJECT_KEY")
if not project_id or not project_key:
    sys.exit("Set MOSS_PROJECT_ID and MOSS_PROJECT_KEY")

client = httpx.Client(
    base_url="https://inference.moss.dev/v1",
    headers={"Authorization": f"Bearer {project_id}:{project_key}"},
    timeout=30,
)

response = client.post(
    "/tasks",
    json={
        "goal": "Return the main heading of the page, and nothing else.",
        "environment": {"type": "browser", "start_url": "https://example.com"},
        "model": "moss-fast",
        "limits": {"max_runtime_seconds": 300, "max_cost_usd": 0.25},
    },
)
if response.status_code != 202:
    sys.exit(f"create failed: {response.status_code} {response.text}")
task = response.json()
print(f"task:     {task['id']}")

started = time.monotonic()
while task["status"] in ("queued", "running"):
    if time.monotonic() - started > 360:
        sys.exit("gave up waiting; the task is still running")
    time.sleep(2)
    response = client.get(f"/tasks/{task['id']}")
    response.raise_for_status()
    task = response.json()

print(f"status:   {task['status']}")
print(f"duration: {time.monotonic() - started:.0f}s")
print(f"cost:     ${task['usage']['cost']['total_usd']:.4f}")

if task["status"] != "completed":
    sys.exit(f"error:    {task['error']}")
print(f"result:   {task['result']['output_text']}")
