from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from agno.knowledge.document import Document

from agno_moss.runtime import MossRuntime


@pytest.fixture
def runtime(mock_moss_client):
    with patch("agno_moss.runtime.MossClient", return_value=mock_moss_client):
        rt = MossRuntime(
            index_name="test-index",
            project_id="test-proj-id",
            project_key="test-proj-key",
        )
        rt._client = mock_moss_client
        return rt


# ------------------------------------------------------------------
# Initialization & _run tests
# ------------------------------------------------------------------


def test_init_missing_credentials(monkeypatch):
    monkeypatch.delenv("MOSS_PROJECT_ID", raising=False)
    monkeypatch.delenv("MOSS_PROJECT_KEY", raising=False)
    with pytest.raises(ValueError, match="Moss credentials required"):
        MossRuntime(index_name="test-index", project_id=None, project_key=None)


def test_run_without_running_event_loop(runtime):
    async def sample():
        return "sync-completed"

    result = runtime._run(sample())
    assert result == "sync-completed"


async def test_run_with_active_running_event_loop(runtime):
    async def sample():
        return "thread-pool-completed"

    result = runtime._run(sample())
    assert result == "thread-pool-completed"


# ------------------------------------------------------------------
# Conversion & Roundtrip tests
# ------------------------------------------------------------------


def test_to_moss_doc(runtime):
    doc = Document(
        id="doc-1",
        content="Semantic text snippet",
        meta_data={"category": "ai", "score_hint": 42},
        name="intro",
        content_id="cid-99",
    )
    moss_doc = runtime._to_moss_doc(doc, content_hash="hash-123")
    assert moss_doc.id == "doc-1"
    assert moss_doc.text == "Semantic text snippet"
    assert moss_doc.metadata["content_hash"] == "hash-123"
    assert moss_doc.metadata["content_id"] == "cid-99"
    assert moss_doc.metadata["name"] == "intro"
    assert moss_doc.metadata["category"] == "ai"
    assert moss_doc.metadata["score_hint"] == "42"


def test_to_document(runtime):
    raw_result = MagicMock()
    raw_result.id = "doc-1"
    raw_result.text = "Retrieved text"
    raw_result.score = 0.92
    raw_result.metadata = {"name": "doc-name", "content_id": "cid-1", "tag": "prod"}

    converted = runtime._to_document(raw_result)
    assert converted.id == "doc-1"
    assert converted.content == "Retrieved text"
    assert converted.name == "doc-name"
    assert converted.content_id == "cid-1"
    assert converted.meta_data["_score"] == "0.92"
    assert converted.meta_data["tag"] == "prod"


def test_document_roundtrip(runtime):
    original = Document(
        id="rt-1",
        content="Roundtrip verification",
        meta_data={"author": "moss-user"},
        name="roundtrip",
        content_id="cid-rt",
    )
    moss_doc = runtime._to_moss_doc(original, content_hash="hash-xyz")
    restored = runtime._to_document(moss_doc)

    assert restored.id == original.id
    assert restored.content == original.content
    assert restored.name == original.name
    assert restored.content_id == original.content_id
    assert restored.meta_data["content_hash"] == "hash-xyz"
    assert restored.meta_data["author"] == "moss-user"


# ------------------------------------------------------------------
# Insert / Upsert tests
# ------------------------------------------------------------------


def test_upsert_available(runtime):
    assert runtime.upsert_available() is True


async def test_upsert_creates_index_when_missing(runtime, mock_moss_client):
    mock_moss_client.list_indexes.return_value = []
    doc = Document(id="d1", content="new doc")

    await runtime.async_upsert(content_hash="h1", documents=[doc])

    mock_moss_client.create_index.assert_awaited_once()
    mock_moss_client.load_index.assert_awaited_once()
    assert runtime._index_loaded is True


async def test_upsert_adds_docs_when_index_exists(runtime, mock_moss_client):
    idx_mock = MagicMock()
    idx_mock.name = runtime.index_name
    mock_moss_client.list_indexes.return_value = [idx_mock]
    doc = Document(id="d1", content="existing doc")

    await runtime.async_upsert(content_hash="h1", documents=[doc])

    mock_moss_client.add_docs.assert_awaited_once()
    mock_moss_client.load_index.assert_awaited_once()


def test_insert_delegates_to_upsert(runtime):
    with patch.object(runtime, "upsert") as mock_upsert:
        doc = Document(id="d1", content="delegated")
        runtime.insert(content_hash="h1", documents=[doc])
        mock_upsert.assert_called_once_with(content_hash="h1", documents=[doc], filters=None)


async def test_async_insert_delegates_to_async_upsert(runtime):
    with patch.object(runtime, "async_upsert", new_callable=AsyncMock) as mock_async_upsert:
        doc = Document(id="d1", content="delegated async")
        await runtime.async_insert(content_hash="h1", documents=[doc])
        mock_async_upsert.assert_awaited_once_with(content_hash="h1", documents=[doc], filters=None)


def test_upsert_empty_list_noop(runtime, mock_moss_client):
    runtime.upsert(content_hash="h1", documents=[])
    mock_moss_client.create_index.assert_not_called()
    mock_moss_client.add_docs.assert_not_called()


# ------------------------------------------------------------------
# Search tests
# ------------------------------------------------------------------


def test_search_with_results(runtime, mock_moss_client):
    hit = MagicMock()
    hit.id = "hit-sync"
    hit.text = "Sync found text"
    hit.score = 0.95
    hit.metadata = {"tag": "sync"}

    query_res = MagicMock()
    query_res.docs = [hit]
    mock_moss_client.query.return_value = query_res

    results = runtime.search("sync query", limit=4, filters={"tag": "sync"})

    mock_moss_client.query.assert_awaited_once()
    args, kwargs = mock_moss_client.query.call_args
    assert args[0] == runtime.index_name
    assert args[1] == "sync query"
    assert kwargs["options"].top_k == 4
    assert kwargs["options"].alpha == pytest.approx(runtime.alpha)
    assert kwargs["options"].filter == {"tag": "sync"}

    assert len(results) == 1
    assert results[0].id == "hit-sync"
    assert results[0].content == "Sync found text"


async def test_async_search(runtime, mock_moss_client):
    hit = MagicMock()
    hit.id = "hit-1"
    hit.text = "Found text"
    hit.score = 0.88
    hit.metadata = {"tag": "test"}

    query_res = MagicMock()
    query_res.docs = [hit]
    mock_moss_client.query.return_value = query_res

    results = await runtime.async_search("find query", limit=3, filters={"tag": "test"})

    mock_moss_client.query.assert_awaited_once()
    args, kwargs = mock_moss_client.query.call_args
    assert args[0] == runtime.index_name
    assert args[1] == "find query"
    assert kwargs["options"].top_k == 3
    assert kwargs["options"].alpha == pytest.approx(runtime.alpha)
    assert kwargs["options"].filter == {"tag": "test"}

    assert len(results) == 1
    assert results[0].id == "hit-1"
    assert results[0].content == "Found text"


def test_search_empty_docs(runtime, mock_moss_client):
    mock_moss_client.query.return_value = MagicMock(docs=[])
    results = runtime.search("empty search")
    assert results == []


# ------------------------------------------------------------------
# Existence checks
# ------------------------------------------------------------------


async def test_exists_and_async_exists(runtime, mock_moss_client):
    idx_mock = MagicMock()
    idx_mock.name = runtime.index_name
    mock_moss_client.list_indexes.return_value = [idx_mock]

    assert runtime.exists() is True
    assert await runtime.async_exists() is True

    mock_moss_client.list_indexes.return_value = []
    assert runtime.exists() is False
    assert await runtime.async_exists() is False


async def test_name_exists_and_async_name_exists(runtime, mock_moss_client):
    idx_mock = MagicMock()
    idx_mock.name = runtime.index_name
    mock_moss_client.list_indexes.return_value = [idx_mock]

    assert runtime.name_exists(runtime.index_name) is True
    assert await runtime.async_name_exists(runtime.index_name) is True

    assert runtime.name_exists("other-name") is False
    assert await runtime.async_name_exists("other-name") is False


def test_id_exists(runtime, mock_moss_client):
    mock_moss_client.get_docs.return_value = [MagicMock(id="id-1")]
    assert runtime.id_exists("id-1") is True

    mock_moss_client.get_docs.return_value = []
    assert runtime.id_exists("missing-id") is False


def test_content_hash_exists(runtime, mock_moss_client):
    runtime._index_loaded = False
    assert runtime.content_hash_exists("hash-123") is False
    mock_moss_client.query.assert_not_called()

    runtime._index_loaded = True
    query_res = MagicMock()
    query_res.docs = [MagicMock(id="doc-1")]
    mock_moss_client.query.return_value = query_res

    assert runtime.content_hash_exists("hash-123") is True


# ------------------------------------------------------------------
# Lifecycle & Deletion tests
# ------------------------------------------------------------------


def test_create(runtime, mock_moss_client):
    idx_mock = MagicMock()
    idx_mock.name = runtime.index_name
    mock_moss_client.list_indexes.return_value = [idx_mock]

    runtime.create()
    mock_moss_client.load_index.assert_awaited_once()


async def test_async_create(runtime, mock_moss_client):
    idx_mock = MagicMock()
    idx_mock.name = runtime.index_name
    mock_moss_client.list_indexes.return_value = [idx_mock]

    await runtime.async_create()
    mock_moss_client.load_index.assert_awaited_once()


async def test_drop_and_async_drop(runtime, mock_moss_client):
    runtime._index_loaded = True
    runtime.drop()
    mock_moss_client.delete_index.assert_awaited_with(runtime.index_name)
    assert runtime._index_loaded is False

    runtime._index_loaded = True
    await runtime.async_drop()
    mock_moss_client.delete_index.assert_awaited_with(runtime.index_name)
    assert runtime._index_loaded is False


def test_delete(runtime, mock_moss_client):
    runtime._index_loaded = True
    assert runtime.delete() is True
    assert runtime._index_loaded is False


def test_delete_by_id(runtime, mock_moss_client):
    assert runtime.delete_by_id("doc-1") is True
    mock_moss_client.delete_docs.assert_awaited_once_with(runtime.index_name, ["doc-1"])


def test_unsupported_deletions(runtime):
    assert runtime.delete_by_name("name") is False
    assert runtime.delete_by_metadata({"k": "v"}) is False
    assert runtime.delete_by_content_id("cid-1") is False


def test_misc(runtime):
    assert runtime.get_supported_search_types() == ["vector", "keyword", "hybrid"]
    runtime.optimize()
