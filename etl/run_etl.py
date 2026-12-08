import os

from etl.db import get_engine
from etl.extract import extract
from etl.load import load
from etl.transform import transform


def main():
    csv_path = os.getenv("CSV_PATH", "data/raw/sales.csv")

    print(f"Extracting from {csv_path} ...")
    raw = extract(csv_path)
    print(f"  {len(raw)} raw rows")

    clean = transform(raw)
    print(f"  {len(clean)} clean rows ({len(raw) - len(clean)} removed)")

    count = load(clean, get_engine())
    print(f"Loaded {count} rows into table 'sales'")


if __name__ == "__main__":
    main()
