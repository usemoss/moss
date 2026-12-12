# moss-connector-mongodb

MongoDB source connector for Moss. Self-contained, no separate core package to install.

## Install

```bash
pip install moss-connector-mongodb
```

Pulls `pymongo` as a dependency.

## Usage

```python
import asyncio
from moss import DocumentInfo
from moss_connector_mongodb import MongoDBConnector, ingest

async def main():
    source = MongoDBConnector(
        uri="mongodb://localhost:27017",
        database="shop",
        collection="articles",
        mapper=lambda r: DocumentInfo(
            id=str(r["_id"]),
            text=r["body"],
            metadata={"title": r["title"]},
        ),
        filter={"status": "published"},                # optional
        projection={"_id": 1, "title": 1, "body": 1},  # optional
    )

    result = await ingest(
        source,
        project_id="your_project_id",
        project_key="your_project_key",
        index_name="articles",
    )
    print(f"copied {result.doc_count} rows")

asyncio.run(main())
```

Use `auto_id=True` when your mapper does not have a stable primary key and you want Moss to generate UUID document IDs.

Use `batch_size` (default `500`) to stream large sources in bounded chunks without materialising the entire source in memory, and `mode="upsert"` (default `"create"`) to incrementally upsert into an existing index instead of recreating it from scratch. Note that `mode="upsert"` requires stable document IDs from your mapper and cannot be combined with `auto_id=True`. Because batches are committed incrementally, a multi-batch `mode="create"` run that fails partway through leaves a partial index; if you use stable IDs, re-ingest the full source with `mode="upsert"` to overwrite by ID without recreating the index (runs with `auto_id=True` cannot use this recovery path).

MongoDB's `_id` is a `bson.ObjectId`. Wrap it with `str()` in your mapper to render the hex string.

## Layout

```
src/
├── __init__.py      # re-exports MongoDBConnector and ingest
├── connector.py     # MongoDBConnector class
└── ingest.py        # ingest() - keep in sync with the other connector packages
```

## Tests

```bash
pip install -e ".[dev]"
pytest tests/test_mongodb.py -v                       # mocked Moss + mocked Mongo
pytest tests/test_integration_mongodb_moss.py -v -s   # live Moss + local Mongo
```

The live integration test expects a Mongo at `mongodb://localhost:27017` - edit `MONGODB_URI` at the top of the test file to change.
