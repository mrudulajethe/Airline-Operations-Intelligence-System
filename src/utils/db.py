import os
from dotenv import load_dotenv
from sqlalchemy import create_engine


def get_database_url() -> str:
    """
    Builds the PostgreSQL connection URL from environment variables.
    """

    load_dotenv()

    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    database = os.getenv("POSTGRES_DB", "airline_ops")
    user = os.getenv("POSTGRES_USER", "airline_user")
    password = os.getenv("POSTGRES_PASSWORD", "airline_password")

    return f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{database}"


def get_engine():
    """
    Creates a SQLAlchemy engine for PostgreSQL.
    """

    database_url = get_database_url()
    return create_engine(database_url)