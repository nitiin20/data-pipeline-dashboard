import os

from dotenv import load_dotenv
from sqlalchemy import create_engine

# Read the settings from the .env file into environment variables
load_dotenv()


def get_engine():
    """Create a SQLAlchemy engine (a connection factory) for PostgreSQL."""
    user = os.getenv("POSTGRES_USER")
    password = os.getenv("POSTGRES_PASSWORD")
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("POSTGRES_DB")

    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db_name}"
    return create_engine(url)
