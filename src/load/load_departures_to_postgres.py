import pandas as pd
from sqlalchemy import text

from src.utils.db import get_engine


PROCESSED_DATA_PATH = "data/processed/cleaned_international_departures.csv"
CREATE_TABLE_SQL_PATH = "sql/create_tables.sql"
TABLE_NAME = "international_departures"


def run_sql_file(sql_path: str) -> None:
    """
    Executes a SQL file against the PostgreSQL database.
    """

    engine = get_engine()

    with open(sql_path, "r") as file:
        sql_script = file.read()

    with engine.begin() as connection:
        connection.execute(text(sql_script))

    print(f"Executed SQL file: {sql_path}")


def load_csv_to_postgres() -> None:
    """
    Loads the cleaned departures CSV into PostgreSQL in chunks.
    """

    engine = get_engine()

    chunk_size = 50_000
    total_rows_loaded = 0

    print("Loading cleaned data into PostgreSQL...")

    for i, chunk in enumerate(pd.read_csv(PROCESSED_DATA_PATH, chunksize=chunk_size)):
        print(f"Loading chunk {i + 1}...")

        chunk.to_sql(
            TABLE_NAME,
            engine,
            if_exists="append",
            index=False,
            method="multi",
            chunksize=5_000,
        )

        total_rows_loaded += len(chunk)

    print("PostgreSQL load complete.")
    print(f"Total rows loaded: {total_rows_loaded:,}")


def main():
    run_sql_file(CREATE_TABLE_SQL_PATH)
    load_csv_to_postgres()


if __name__ == "__main__":
    main()