import pandas as pd


def transform(df):
    """Clean the raw sales data and add a total_amount column."""
    df = df.copy()  # work on a copy, never change the original

    # 1. Remove extra spaces: " Keyboard " -> "Keyboard"
    for col in ["product", "category", "region"]:
        df[col] = df[col].str.strip()

    # 2. Consistent capitals: "south" / "SOUTH" -> "South"
    df["region"] = df["region"].str.title()

    # 3. Convert to proper types. Bad values become empty (NaT / NaN)
    df["order_date"] = pd.to_datetime(df["order_date"], format="%Y-%m-%d", errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

    # 4. Drop rows with any empty value (missing qty, missing price, bad date)
    df = df.dropna()

    # 5. Drop impossible values (negative quantity or price)
    df = df[(df["quantity"] > 0) & (df["unit_price"] >= 0)]

    # 6. Drop duplicate orders, keep the first one
    df = df.drop_duplicates(subset="order_id", keep="first")

    # 7. Final types: whole-number quantity, plain date (no time)
    df["quantity"] = df["quantity"].astype(int)
    df["order_date"] = df["order_date"].dt.date

    # 8. New column: total = quantity x price
    df["total_amount"] = (df["quantity"] * df["unit_price"]).round(2)

    return df.reset_index(drop=True)


