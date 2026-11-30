"""Shared fixtures for elevenlabs-moss test suite."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from elevenlabs_moss import MossClientTool


@pytest.fixture
def mock_moss_client():
    """Provide a mocked MossClient with async methods."""
    client = MagicMock()
    client.load_index = AsyncMock()
    client.query = AsyncMock()
    return client


@pytest.fixture
def tool(mock_moss_client):
    """Provide a MossClientTool instance wired to a mocked client."""
    with patch("elevenlabs_moss.moss_client_tool.MossClient", return_value=mock_moss_client):
        tool_instance = MossClientTool(
            index_name="test-kb",
            project_id="test-pid",
            project_key="test-pkey",
        )
        tool_instance._client = mock_moss_client
        return tool_instance
