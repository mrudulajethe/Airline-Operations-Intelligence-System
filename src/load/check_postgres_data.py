import pandas as pd

from src.utils.db import get_engine


def run_query(query: str) -> pd.DataFrame:
    engine = get_engine()
    return pd.read_sql(query, engine)


def main():
    print("Checking PostgreSQL table...")

    row_count_query = """
        SELECT COUNT(*) AS row_count
        FROM international_departures;
    """

    date_range_query = """
        SELECT
            MIN(data_date) AS min_date,
            MAX(data_date) AS max_date
        FROM international_departures;
    """

    top_airports_query = """
        SELECT
            us_gateway_airport,
            SUM(total_departures) AS total_departures
        FROM international_departures
        GROUP BY us_gateway_airport
        ORDER BY total_departures DESC
        LIMIT 10;
    """

    top_carriers_query = """
        SELECT
            carrier,
            SUM(total_departures) AS total_departures
        FROM international_departures
        GROUP BY carrier
        ORDER BY total_departures DESC
        LIMIT 10;
    """

    top_routes_query = """
        SELECT
            airport_pair,
            SUM(total_departures) AS total_departures
        FROM international_departures
        GROUP BY airport_pair
        ORDER BY total_departures DESC
        LIMIT 10;
    """

    print("\nRow count:")
    print(run_query(row_count_query))

    print("\nDate range:")
    print(run_query(date_range_query))

    print("\nTop 10 U.S. gateway airports:")
    print(run_query(top_airports_query))

    print("\nTop 10 carriers:")
    print(run_query(top_carriers_query))

    print("\nTop 10 routes:")
    print(run_query(top_routes_query))


if __name__ == "__main__":
    main()