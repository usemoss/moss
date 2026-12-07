"""Unit tests for ElevenLabs MossClientTool adapter."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from elevenlabs_moss import MossClientTool


def test_init_defaults(mock_moss_client):
    """Verify default initialization parameters."""
    with patch("elevenlabs_moss.moss_client_tool.MossClient", return_value=mock_moss_client):
        tool = MossClientTool(index_name="faq-index")
        assert tool._index_name == "faq-index"
        assert tool._tool_name == "search_knowledge_base"
        assert tool._top_k == 5
        assert tool._alpha == pytest.approx(0.8)
        assert tool._result_prefix == "Relevant knowledge base results:\n\n"
        assert tool._index_loaded is False


def test_init_custom_options(mock_moss_client):
    """Verify custom parameters are preserved."""
    with patch("elevenlabs_moss.moss_client_tool.MossClient", return_value=mock_moss_client):
        tool = MossClientTool(
            index_name="custom-index",
            tool_name="custom_search",
            top_k=10,
            alpha=0.5,
            result_prefix="Custom:\n",
        )
        assert tool._index_name == "custom-index"
        assert tool._tool_name == "custom_search"
        assert tool._top_k == 10
        assert tool._alpha == pytest.approx(0.5)
        assert tool._result_prefix == "Custom:\n"


async def test_load_index(tool, mock_moss_client):
    """Verify load_index calls client and marks index ready."""
    assert tool._index_loaded is False
    await tool.load_index()

    mock_moss_client.load_index.assert_awaited_once_with("test-kb")
    assert tool._index_loaded is True


async def test_search_unloaded_index_raises_runtime_error(tool):
    """Verify search raises RuntimeError before load_index is called."""
    assert tool._index_loaded is False
    err_pattern = r"Index 'test-kb' not loaded\. Call await load_index\(\) first\."
    with pytest.raises(RuntimeError, match=err_pattern):
        await tool.search("query text")


async def test_search_query_delegation(tool, mock_moss_client):
    """Verify search delegates query with configured options and returns formatted text."""
    tool._index_loaded = True

    hit = MagicMock()
    hit.text = "Moss semantic search powers agents"
    hit.score = 0.9456
    hit.metadata = {"source": "manual.md"}

    query_res = MagicMock(docs=[hit], time_taken_ms=12.4)
    mock_moss_client.query.return_value = query_res

    output = await tool.search("semantic search")

    mock_moss_client.query.assert_awaited_once()
    args, kwargs = mock_moss_client.query.call_args
    assert args[0] == "test-kb"
    assert args[1] == "semantic search"
    assert kwargs["options"].top_k == tool._top_k
    assert kwargs["options"].alpha == pytest.approx(tool._alpha)

    assert "1. Moss semantic search powers agents (source=manual.md, score=0.946)" in output


def test_register(tool):
    """Verify register binds _callback with async flag."""
    mock_client_tools = MagicMock()
    tool.register(mock_client_tools)

    mock_client_tools.register.assert_called_once_with(
        "search_knowledge_base",
        tool._callback,
        is_async=True,
    )


async def test_callback_empty_or_missing_query(tool):
    """Verify callback handles missing, empty, or whitespace-only queries."""
    assert await tool._callback({}) == "No query provided."
    assert await tool._callback({"query": ""}) == "No query provided."
    assert await tool._callback({"query": "   \n\t  "}) == "No query provided."
    assert await tool._callback({"query": None}) == "No query provided."


async def test_callback_success(tool):
    """Verify callback forwards query to search."""
    with patch.object(tool, "search", new_callable=AsyncMock) as mock_search:
        mock_search.return_value = "Formatted search output"
        result = await tool._callback({"query": "how does moss work?"})

        assert result == "Formatted search output"
        mock_search.assert_awaited_once_with("how does moss work?")


async def test_callback_search_exception_fallback(tool):
    """Verify callback catches search errors and returns user-friendly fallback."""
    with patch.object(tool, "search", new_callable=AsyncMock) as mock_search:
        mock_search.side_effect = RuntimeError("Upstream connection failure")
        result = await tool._callback({"query": "trigger error"})

        assert result == "Search unavailable. Please try again later."


def test_format_results_empty(tool):
    """Verify _format_results handles empty document list."""
    formatted = tool._format_results([])
    assert formatted == "Relevant knowledge base results:"


def test_format_results_field_variations(tool):
    """Verify _format_results formats scores, sources, and missing values accurately."""
    doc1 = MagicMock(text="Doc with score and source", score=0.8888, metadata={"source": "api.md"})
    doc2 = MagicMock(text="Doc with score only", score=0.75, metadata={})
    doc3 = MagicMock(text="Doc with source only", score=None, metadata={"source": "faq.txt"})
    doc4 = MagicMock(text="Bare document", score=None, metadata=None)
    doc5 = MagicMock(text=None, score=None, metadata={"source": "empty.md"})

    formatted = tool._format_results([doc1, doc2, doc3, doc4, doc5])
    expected = "\n".join(
        [
            "Relevant knowledge base results:",
            "",
            "1. Doc with score and source (source=api.md, score=0.889)",
            "2. Doc with score only (score=0.750)",
            "3. Doc with source only (source=faq.txt)",
            "4. Bare document",
            "5.  (source=empty.md)",
        ]
    )
    assert formatted == expected
