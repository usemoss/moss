from unittest.mock import AsyncMock, MagicMock

import pytest


@pytest.fixture
def mock_moss_client():
    client = MagicMock()
    client.list_indexes = AsyncMock(return_value=[])
    client.create_index = AsyncMock(return_value={"status": "created"})
    client.load_index = AsyncMock(return_value=True)
    client.add_docs = AsyncMock(return_value={"status": "success", "inserted": 1})
    client.get_docs = AsyncMock(return_value=[])
    client.delete_docs = AsyncMock(return_value=True)
    client.delete_index = AsyncMock(return_value=True)
    client.query = AsyncMock(return_value=MagicMock(docs=[]))
    return client
