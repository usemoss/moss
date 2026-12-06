# /// script
# requires-python = ">=3.11"
# dependencies = ["moss>=1.28.0"]
# ///
import asyncio
import json
import os
import sys
import time
from pathlib import Path

from moss import DocumentInfo, MossClient, MutationOptions

INDEX = "moss-inference-demo-medicare"
POLICY = Path(__file__).parent / "policy.json"


async def main():
    project_id = os.environ.get("MOSS_PROJECT_ID")
    project_key = os.environ.get("MOSS_PROJECT_KEY")
    if not project_id or not project_key:
        sys.exit("Set MOSS_PROJECT_ID and MOSS_PROJECT_KEY")

    docs = [DocumentInfo(id=d["id"], text=d["text"]) for d in json.loads(POLICY.read_text(encoding="utf-8"))]
    client = MossClient(project_id, project_key)
    started = time.monotonic()

    existing = {index.name for index in await client.list_indexes()}
    if INDEX in existing:
        print(f"Updating {INDEX} with {len(docs)} documents")
        await client.add_docs(INDEX, docs, MutationOptions(upsert=True))
    else:
        print(f"Creating {INDEX} with {len(docs)} documents")
        await client.create_index(INDEX, docs)

    while True:
        info = await client.get_index(INDEX)
        if info.status.lower() == "ready":
            break
        if time.monotonic() - started > 300:
            sys.exit(f"{INDEX} is still {info.status} after 5 minutes")
        await asyncio.sleep(2)

    print(f"{INDEX} is ready: {info.doc_count} documents, {time.monotonic() - started:.1f}s")


asyncio.run(main())
