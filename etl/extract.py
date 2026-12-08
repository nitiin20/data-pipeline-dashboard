import pandas as pd


def extract(csv_path):
    """Read the raw CSV file into a pandas DataFrame (a table in memory)."""
    return pd.read_csv(csv_path)
