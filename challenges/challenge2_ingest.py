"""Challenge 2 · Ingestion: from Postgres to the object storage, as Parquet.

Run:  python -m challenges.challenge2_ingest
"""
from lib.connection import buckets, query, s3, upload_parquet  # noqa: F401


def ingest() -> None:
    """Copy the tables `users` and `events` to Parquet in the bucket `raw`.

    It must write  raw/users.parquet  and  raw/events.parquet,
    with the same columns and rows as the source tables.
    """
    


if __name__ == "__main__":
    ingest()
