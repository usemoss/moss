"""Copy rows into a Moss index."""

from __future__ import annotations

import uuid
from collections.abc import Iterable, Iterator
from itertools import islice
from typing import Literal

from moss import DocumentInfo, MossClient, MutationOptions, MutationResult


def _replace_doc_id(doc: DocumentInfo) -> DocumentInfo:
    return DocumentInfo(
        id=str(uuid.uuid4()),
        text=doc.text,
        metadata=getattr(doc, "metadata", None),
        embedding=getattr(doc, "embedding", None),
    )


def _iter_batches(
    docs: Iterable[DocumentInfo],
    batch_size: int,
) -> Iterator[list[DocumentInfo]]:
    it = iter(docs)
    while batch := list(islice(it, batch_size)):
        yield batch


async def ingest(
    source: Iterable[DocumentInfo],
    project_id: str,
    project_key: str,
    index_name: str,
    model_id: str | None = None,
    auto_id: bool = False,
    batch_size: int = 500,
    mode: Literal["create", "upsert"] = "create",
) -> MutationResult | None:
    """Copy `DocumentInfo` items from `source` into a Moss index in bounded batches."""
    if batch_size <= 0:
        raise ValueError("batch_size must be a positive integer")
    if mode not in ("create", "upsert"):
        raise ValueError(f"Unsupported ingest mode: {mode!r}")

    docs: Iterable[DocumentInfo] = (_replace_doc_id(doc) for doc in source) if auto_id else source
    batches = _iter_batches(docs, batch_size)
    first_batch = next(batches, None)
    if first_batch is None:
        return None

    client = MossClient(project_id, project_key)
    upsert_options = MutationOptions(upsert=True)

    if mode == "upsert":
        index_exists = any(idx.name == index_name for idx in await client.list_indexes())
        if index_exists:
            result = await client.add_docs(index_name, first_batch, options=upsert_options)
        else:
            result = await client.create_index(index_name, first_batch, model_id=model_id)
    else:
        result = await client.create_index(index_name, first_batch, model_id=model_id)

    total_docs = getattr(result, "doc_count", len(first_batch))
    for batch in batches:
        result = await client.add_docs(index_name, batch, options=upsert_options)
        total_docs += getattr(result, "doc_count", len(batch))

    if hasattr(result, "doc_count"):
        result.doc_count = total_docs
    return result
