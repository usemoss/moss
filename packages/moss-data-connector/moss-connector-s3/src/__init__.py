"""Amazon S3 connector package.

Reads objects from an S3 bucket into a Moss index, with an optional
``watch()`` loop that incrementally syncs changes in the bucket.
"""

from .aio import ingest
from .connector import S3Connector
from .ingest import IngestResult
from .watch import watch

__all__ = ["IngestResult", "S3Connector", "ingest", "watch"]
