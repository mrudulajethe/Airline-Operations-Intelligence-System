import pandas as pd

from src.utils.db import get_engine


def run_query(query: str) -> pd.DataFrame:
    engine = get_engine()
    return pd.read_sql(query, engine)


def main():
    queries = {
        "mart_airport_congestion": """
            SELECT COUNT(*) AS row_count
            FROM mart_airport_congestion;
        """,
        "mart_carrier_performance": """
            SELECT COUNT(*) AS row_count
            FROM mart_carrier_performance;
        """,
        "mart_route_reliability": """
            SELECT COUNT(*) AS row_count
            FROM mart_route_reliability;
        """,
        "mart_monthly_operations": """
            SELECT COUNT(*) AS row_count
            FROM mart_monthly_operations;
        """,
        "mart_what_if_scenarios": """
            SELECT COUNT(*) AS row_count
            FROM mart_what_if_scenarios;
        """,
    }

    for name, query in queries.items():
        print("\n" + "=" * 70)
        print(name)
        print("=" * 70)
        print(run_query(query))


if __name__ == "__main__":
    main()