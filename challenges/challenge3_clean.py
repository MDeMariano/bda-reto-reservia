"""Challenge 3 · Data that you can trust, and one metric.

The two functions receive DataFrames with the same columns as the tables
(`events`: id, user_id, event_type, ts, payload; `users`: id, email, plan, signup_date).
Write your decisions in DEFINITION.md.
"""
import polars as pl


def clean(events: pl.DataFrame, users: pl.DataFrame) -> pl.DataFrame:
    """Return only the events that you can trust for the metric."""
    return (
        events
        .join(users, on="user_id", how="inner")
        .filter(
            pl.col("sign_up_date").is_not_null()
            & (pl.col("ts") >= pl.col("sign_up_date"))
        )
        .drop("sign_up_date")
    )


def monthly_churn(events: pl.DataFrame, users: pl.DataFrame) -> pl.DataFrame:
    """Receives events that are ALREADY clean. Returns one row per month with the columns:

    month (text 'YYYY-MM'), base (int), churned (int), rate (float, churned/base)
    """
    raise NotImplementedError("TODO")
