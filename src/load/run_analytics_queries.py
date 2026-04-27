import pandas as pd

from src.utils.db import get_engine


QUERIES = {
    "top_airports": """
        SELECT
            us_gateway_airport,
            SUM(total_departures) AS total_departures,
            ROUND(AVG(congestion_proxy_score), 2) AS avg_congestion_proxy_score
        FROM international_departures
        GROUP BY us_gateway_airport
        ORDER BY total_departures DESC
        LIMIT 10;
    """,

    "top_carriers": """
        SELECT
            carrier,
            SUM(total_departures) AS total_departures,
            ROUND(AVG(route_reliability_proxy_score), 2) AS avg_reliability_proxy_score
        FROM international_departures
        GROUP BY carrier
        ORDER BY total_departures DESC
        LIMIT 10;
    """,

    "top_routes": """
        SELECT
            airport_pair,
            SUM(total_departures) AS total_departures,
            COUNT(DISTINCT carrier) AS number_of_carriers,
            ROUND(AVG(route_reliability_proxy_score), 2) AS avg_reliability_proxy_score
        FROM international_departures
        GROUP BY airport_pair
        ORDER BY total_departures DESC
        LIMIT 10;
    """,

    "peak_months": """
        SELECT
            year,
            month,
            month_name,
            SUM(total_departures) AS total_departures,
            COUNT(DISTINCT carrier) AS active_carriers,
            COUNT(DISTINCT airport_pair) AS active_routes
        FROM international_departures
        GROUP BY year, month, month_name
        ORDER BY total_departures DESC
        LIMIT 10;
    """,
}


def main():
    engine = get_engine()

    for query_name, query in QUERIES.items():
        print("\n" + "=" * 80)
        print(f"QUERY: {query_name}")
        print("=" * 80)

        df = pd.read_sql(query, engine)
        print(df)


if __name__ == "__main__":
    main()