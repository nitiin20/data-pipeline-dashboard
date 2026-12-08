from sqlalchemy import text


def load(df, engine):
    """Replace all rows in the sales table with the clean data."""
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE sales"))
        df.to_sql("sales", conn, if_exists="append", index=False)
    return len(df)



