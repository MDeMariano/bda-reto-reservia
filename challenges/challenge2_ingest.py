"""Challenge 2 · Ingestion: from Postgres to the object storage, as Parquet.

Run:  python -m challenges.challenge2_ingest
"""
from lib.connection import buckets, query, s3, upload_parquet  # noqa: F401

def ingest() -> None:
    """Copy the tables `users` and `events` to Parquet in the bucket `raw`.

    It must write  raw/users.parquet  and  raw/events.parquet,
    with the same columns and rows as the source tables.
    """
    sthr = s3()
    sthr.create_bucket(Bucket="raw")
    print(buckets())
    df_users = query("SELECT * FROM users;")
    df_events = query("SELECT * FROM events;")

    upload_parquet(df_users,"raw","users.parquet")
    upload_parquet(df_events,"raw","events.parquet")

if __name__ == "__main__":
    ingest()
