"""Unit tests for ingest() against SQLite and in-memory sources. No network.

We patch `moss_connector_sqlite.ingest.MossClient` so ingest() builds a fake client
instead of a real one.
"""

from __future__ import annotations

import sqlite3
import uuid
from dataclasses import dataclass, field
from typing import Any
from unittest.mock import patch

import pytest
from moss import DocumentInfo
from moss_connector_sqlite import SQLiteConnector, ingest


@dataclass(frozen=True)
class FakeMutationResult:
    doc_count: int
    job_id: str = "fake-job-id"
    index_name: str = ""


@dataclass
class FakeIndexInfo:
    name: str


@dataclass
class FakeMossClient:
    """Stand-in for moss.MossClient that records what would be uploaded."""

    calls: list[dict[str, Any]] = field(default_factory=list)
    existing_indexes: list[str] = field(default_factory=list)
    on_write: Any = None

    async def list_indexes(self):
        return [FakeIndexInfo(name=n) for n in self.existing_indexes]

    async def create_index(self, name, docs, model_id=None):
        docs = list(docs)
        self.calls.append({"op": "create_index", "name": name, "docs": docs, "model_id": model_id})
        if self.on_write is not None:
            self.on_write(len(self.calls), len(docs))
        return FakeMutationResult(doc_count=len(docs), index_name=name)

    async def add_docs(self, name, docs, options=None):
        docs = list(docs)
        self.calls.append({"op": "add_docs", "name": name, "docs": docs, "options": options})
        if self.on_write is not None:
            self.on_write(len(self.calls), len(docs))
        return FakeMutationResult(doc_count=len(docs), index_name=name)


@pytest.fixture()
def fake_client():
    """Patch MossClient inside the ingest module so it returns our fake."""
    fake = FakeMossClient()
    with patch("moss_connector_sqlite.ingest.MossClient", return_value=fake):
        yield fake


@pytest.fixture()
def sqlite_db(tmp_path):
    path = tmp_path / "test.db"
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE articles (id INTEGER PRIMARY KEY, title TEXT, body TEXT)")
    conn.executemany(
        "INSERT INTO articles (id, title, body) VALUES (?, ?, ?)",
        [(i, f"Title {i}", f"Body for article {i}") for i in range(1, 4)],
    )
    conn.commit()
    conn.close()
    return str(path)


async def test_ingest_creates_index(sqlite_db, fake_client):
    source = SQLiteConnector(
        database=sqlite_db,
        query="SELECT id, title, body FROM articles",
        mapper=lambda r: DocumentInfo(
            id=str(r["id"]),
            text=r["body"],
            metadata={"title": r["title"]},
        ),
    )

    result = await ingest(source, "fake_id", "fake_key", index_name="articles")

    assert result is not None
    assert result.doc_count == 3
    assert len(fake_client.calls) == 1
    call = fake_client.calls[0]
    assert call["name"] == "articles"
    assert len(call["docs"]) == 3
    assert call["docs"][0].id == "1"
    assert call["docs"][0].text == "Body for article 1"
    assert call["docs"][0].metadata == {"title": "Title 1"}


async def test_auto_id_defaults_to_false(sqlite_db, fake_client):
    source = SQLiteConnector(
        database=sqlite_db,
        query="SELECT id, title, body FROM articles",
        mapper=lambda r: DocumentInfo(
            id=str(r["id"]),
            text=r["body"],
            metadata={"title": r["title"]},
        ),
    )

    await ingest(source, "fake_id", "fake_key", index_name="articles")

    assert len(fake_client.calls) == 1
    docs = fake_client.calls[0]["docs"]
    assert docs[0].id == "1"
    assert docs[1].id == "2"
    assert docs[2].id == "3"


async def test_auto_id_replaces_mapper_id(sqlite_db, fake_client):
    source = SQLiteConnector(
        database=sqlite_db,
        query="SELECT id, title, body FROM articles",
        mapper=lambda r: DocumentInfo(
            id=str(r["id"]),
            text=r["body"],
            metadata={"title": r["title"]},
        ),
    )

    await ingest(
        source,
        "fake_id",
        "fake_key",
        index_name="articles",
        auto_id=True,
    )

    assert len(fake_client.calls) == 1
    docs = fake_client.calls[0]["docs"]
    assert len(docs) == 3
    original_ids = {"1", "2", "3"}
    for doc in docs:
        assert doc.id
        assert uuid.UUID(doc.id)
        assert doc.id not in original_ids
    assert [doc.text for doc in docs] == [
        "Body for article 1",
        "Body for article 2",
        "Body for article 3",
    ]
    assert [doc.metadata for doc in docs] == [
        {"title": "Title 1"},
        {"title": "Title 2"},
        {"title": "Title 3"},
    ]


async def test_empty_source_skips_network_call(fake_client):
    result = await ingest([], "fake_id", "fake_key", "empty")
    assert result is None
    assert fake_client.calls == []


async def test_embedding_passthrough(fake_client):
    """A source of pre-built DocumentInfos (e.g. from a vector DB) works directly."""
    source = [
        DocumentInfo(id="a", text="hi", embedding=[0.1, 0.2, 0.3]),
        DocumentInfo(id="b", text="bye", embedding=[0.4, 0.5, 0.6]),
    ]

    await ingest(source, "fake_id", "fake_key", index_name="vecs")

    docs = fake_client.calls[0]["docs"]
    # Moss stores embeddings as float32, so compare with tolerance.
    assert docs[0].embedding == pytest.approx([0.1, 0.2, 0.3], rel=1e-6)
    assert docs[1].embedding == pytest.approx([0.4, 0.5, 0.6], rel=1e-6)


async def test_batched_ingest_streams_bounded_chunks(fake_client):
    """Generator source of 10k docs is consumed in chunks <= batch_size."""
    yielded = 0

    def doc_stream():
        nonlocal yielded
        for i in range(10_000):
            yielded += 1
            yield DocumentInfo(id=str(i), text=f"doc-{i}")

    observed_yielded: list[int] = []
    fake_client.on_write = lambda _call_idx, _batch_len: observed_yielded.append(yielded)

    result = await ingest(doc_stream(), "fake_id", "fake_key", index_name="big", batch_size=500)

    assert observed_yielded == [500 * i for i in range(1, 21)]

    assert yielded == 10_000
    assert result is not None
    assert result.doc_count == 10_000
    assert len(fake_client.calls) == 20
    assert fake_client.calls[0]["op"] == "create_index"
    assert all(c["op"] == "add_docs" for c in fake_client.calls[1:])
    assert all(len(c["docs"]) <= 500 for c in fake_client.calls)
    assert all(c["options"].upsert is True for c in fake_client.calls[1:])


async def test_upsert_mode_existing_index_skips_create(fake_client):
    fake_client.existing_indexes = ["articles"]
    source = [DocumentInfo(id=str(i), text=f"row-{i}") for i in range(5)]

    result = await ingest(
        source,
        "fake_id",
        "fake_key",
        index_name="articles",
        batch_size=2,
        mode="upsert",
    )

    assert result is not None
    assert result.doc_count == 5
    assert [c["op"] for c in fake_client.calls] == ["add_docs", "add_docs", "add_docs"]
    assert all(c["options"].upsert is True for c in fake_client.calls)


async def test_upsert_mode_missing_index_creates_first_batch(fake_client):
    source = [DocumentInfo(id=str(i), text=f"row-{i}") for i in range(3)]

    result = await ingest(
        source,
        "fake_id",
        "fake_key",
        index_name="new-articles",
        batch_size=2,
        mode="upsert",
    )

    assert result is not None
    assert result.doc_count == 3
    assert [c["op"] for c in fake_client.calls] == ["create_index", "add_docs"]


def test_all_connectors_expose_identical_ingest_signature():
    import importlib.util
    import inspect
    from pathlib import Path

    base = Path(__file__).resolve().parents[2]
    ingest_files = sorted(base.glob("*/src/ingest.py"))
    assert len(ingest_files) == 9

    signatures = {}
    for path in ingest_files:
        spec = importlib.util.spec_from_file_location(path.parent.parent.name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        signatures[path.parent.parent.name] = str(inspect.signature(mod.ingest))

    assert len(set(signatures.values())) == 1, f"Signature drift detected: {signatures}"


async def test_upsert_rejects_auto_id(fake_client):
    with pytest.raises(ValueError, match="auto_id=True cannot be combined with mode='upsert'"):
        await ingest(
            [DocumentInfo(id="1", text="hi")],
            "fake_id",
            "fake_key",
            index_name="articles",
            auto_id=True,
            mode="upsert",
        )
    assert fake_client.calls == []
