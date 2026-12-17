"""Challenge 3 · Data that you can trust, and one metric.

The two functions receive DataFrames with the same columns as the tables
(`events`: id, user_id, event_type, ts, payload; `users`: id, email, plan, signup_date).
Write your decisions in DEFINITION.md.
"""
import polars as pl


def clean(events: pl.DataFrame, users: pl.DataFrame) -> pl.DataFrame:
    """Return only the events that you can trust for the metric."""
    event_columns = events.columns
    real_users = (
        users
        .filter(
            pl.col("email").is_not_null()
            & ~pl.col("email").str.to_lowercase().str.ends_with("@reservia.test")
            & pl.col("signup_date").is_not_null()
        )
        .select(
            pl.col("id").alias("user_id"),
            pl.col("signup_date"),
        )
    )
    return (
        events
        .filter(pl.col("ts").is_not_null() & pl.col("payload").is_not_null())
        .join(real_users, on="user_id", how="inner")
        .filter(pl.col("ts").dt.date() >= pl.col("signup_date"))
        .with_columns(
            pl.col("payload").str.json_path_match("$.event_id").alias("_event_id")
        )
        .filter(pl.col("_event_id").is_not_null() & (pl.col("_event_id").str.strip_chars() != ""))
        .unique(subset="_event_id", keep="first", maintain_order=True)
        .select(event_columns)
    )


def monthly_churn(events: pl.DataFrame, users: pl.DataFrame) -> pl.DataFrame:
    """Receives events that are ALREADY clean. Returns one row per month with the columns:

    month (text 'YYYY-MM'), base (int), churned (int), rate (float, churned/base)
    """
    output_schema = {
        "month": pl.String,
        "base": pl.Int64,
        "churned": pl.Int64,
        "rate": pl.Float64,
    }
    if events.is_empty():
        return pl.DataFrame(schema=output_schema)

    real_users = (
        users
        .filter(
            pl.col("email").is_not_null()
            & ~pl.col("email").str.to_lowercase().str.ends_with("@reservia.test")
            & pl.col("signup_date").is_not_null()
        )
        .select(
            pl.col("id").alias("user_id"),
            pl.col("signup_date"),
        )
    )
    cancellations = (
        events
        .filter(
            pl.col("event_type").is_in(
                ["subscription_cancelled", "subscription_canceled"]
            )
        )
        .join(real_users, on="user_id", how="inner")
        .with_columns(
            pl.col("ts").dt.date().alias("_date"),
            pl.col("ts").dt.truncate("1mo").dt.date().alias("_month"),
        )
        .filter(pl.col("_date") >= pl.col("signup_date"))
        .select("user_id", "_date", "_month")
        .unique()
    )

    first_month = events.select(
        pl.col("ts").dt.truncate("1mo").dt.date().min()
    ).item()
    last_month = events.select(
        pl.col("ts").dt.truncate("1mo").dt.date().max()
    ).item()

    months = []
    current_month = first_month
    while current_month <= last_month:
        months.append(current_month)
        if current_month.month == 12:
            current_month = current_month.replace(year=current_month.year + 1, month=1)
        else:
            current_month = current_month.replace(month=current_month.month + 1)

    rows = []
    for month_start in months:
        active_at_start = set(
            real_users
            .filter(pl.col("signup_date") < pl.lit(month_start))
            .select("user_id")
            .to_series()
            .to_list()
        )
        cancelled_before = set(
            cancellations
            .filter(pl.col("_date") < pl.lit(month_start))
            .select("user_id")
            .to_series()
            .to_list()
        )
        base_users = active_at_start - cancelled_before
        cancelled_this_month = set(
            cancellations
            .filter(pl.col("_month") == pl.lit(month_start))
            .select("user_id")
            .to_series()
            .to_list()
        )
        base = len(base_users)
        churned = len(cancelled_this_month)
        rows.append(
            {
                "month": month_start.strftime("%Y-%m"),
                "base": base,
                "churned": churned,
                "rate": churned / base if base else None,
            }
        )

    return pl.DataFrame(rows, schema=output_schema)
