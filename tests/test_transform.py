import pandas as pd
import pytest

from etl.transform import transform

COLUMNS = ["order_id", "order_date", "product", "category",
           "region", "quantity", "unit_price"]


def make_df(rows):
    """Build a small test DataFrame with the same columns as the CSV."""
    return pd.DataFrame(rows, columns=COLUMNS)


def test_trims_spaces_and_fixes_region():
    df = make_df([[1, "2026-01-01", " Pen ", "Stationery", "south", 2, 1.5]])
    out = transform(df)
    assert out.loc[0, "product"] == "Pen"
    assert out.loc[0, "region"] == "South"


def test_removes_bad_rows():
    df = make_df([
        [1, "2026-01-01", "Pen", "Stationery", "North", 2, 1.0],     # good
        [2, "not-a-date", "Pen", "Stationery", "North", 2, 1.0],     # bad date
        [3, "2026-01-01", "Pen", "Stationery", "North", None, 1.0],  # missing qty
        [4, "2026-01-01", "Pen", "Stationery", "North", -1, 1.0],    # negative qty
        [1, "2026-01-01", "Pen", "Stationery", "North", 2, 1.0],     # duplicate
    ])
    out = transform(df)
    assert list(out["order_id"]) == [1]


def test_calculates_total_amount():
    df = make_df([[1, "2026-01-01", "Pen", "Stationery", "North", 3, 0.99]])
    out = transform(df)
    assert out.loc[0, "total_amount"] == pytest.approx(2.97)
