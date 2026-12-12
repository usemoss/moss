"""Event-loop-friendly wrapper around the shared ``ingest()``.

The template ``ingest.py`` is kept byte-identical across all connector
packages, so per-source concerns live here instead (same pattern as retry
logic per the template rules). Iterating ``S3Connector`` performs
synchronous boto3 network I/O; consuming it directly inside an async
function would block every other coroutine for the duration of the bucket
download. This wrapper pulls bounded batches in a worker thread via
``asyncio.to_thread`` and delegates each batch to the shared ``ingest()``
so S3 downloads never block the event loop or materialize the full bucket.
"""

from __future__ import annotations

import asyncio
from collections.abc import Iterable
from itertools import islice
from typing import Literal

from moss import DocumentInfo

from .ingest import IngestResult, _replace_doc_id
from .ingest import ingest as _ingest


async def ingest(
    source: Iterable[DocumentInfo],
    project_id: str,
    project_key: str,
    index_name: str,
    model_id: str | None = None,
    auto_id: bool = False,
    batch_size: int = 500,
    mode: Literal["create", "upsert"] = "create",
) -> IngestResult | None:
    """Copy ``DocumentInfo`` items from ``source`` into a Moss index in bounded batches.

    Same contract as the shared template ``ingest()``, but batches are pulled
    via ``asyncio.to_thread`` so S3 downloads never block the event loop or
    materialize the full bucket in RAM.
    """
    if batch_size <= 0:
        raise ValueError("batch_size must be a positive integer")
    if mode not in ("create", "upsert"):
        raise ValueError(f"Unsupported ingest mode: {mode!r}")
    if mode == "upsert" and auto_id:
        raise ValueError(
            "auto_id=True cannot be combined with mode='upsert' because random UUIDs "
            "prevent idempotent updates; provide stable document IDs from your mapper."
        )

    docs_iter = (_replace_doc_id(doc) for doc in source) if auto_id else source
    it = iter(docs_iter)
    first_batch = await asyncio.to_thread(lambda: list(islice(it, batch_size)))
    if not first_batch:
        return None

    result = await _ingest(
        first_batch,
        project_id,
        project_key,
        index_name,
        model_id=model_id,
        auto_id=False,
        batch_size=batch_size,
        mode=mode,
    )
    total_docs = result.doc_count if result is not None else len(first_batch)
    job_ids: list[str] = list(result.job_ids) if result is not None else []

    while True:
        batch = await asyncio.to_thread(lambda: list(islice(it, batch_size)))
        if not batch:
            break
        batch_result = await _ingest(
            batch,
            project_id,
            project_key,
            index_name,
            model_id=model_id,
            auto_id=False,
            batch_size=batch_size,
            mode="upsert",
        )
        if batch_result is not None:
            total_docs += batch_result.doc_count
            job_ids.extend(batch_result.job_ids)

    return IngestResult(doc_count=total_docs, job_ids=tuple(job_ids), index_name=index_name)
