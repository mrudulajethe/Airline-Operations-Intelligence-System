import os
import pandas as pd
import numpy as np

from src.utils.db import get_engine


OUTPUT_PATH = "data/processed/model_training_dataset.csv"


def main():
    os.makedirs("data/processed", exist_ok=True)

    engine = get_engine()

    query = """
        SELECT
            year,
            month,
            us_gateway_airport,
            foreign_airport,
            carrier,
            operation_type,
            scheduled_departures,
            charter_departures,
            total_departures,
            scheduled_share,
            charter_share,
            quarter,
            congestion_proxy_score,
            is_peak_travel_month,
            route_reliability_proxy_score
        FROM international_departures
        WHERE total_departures IS NOT NULL
          AND total_departures > 0;
    """

    print("Loading data from PostgreSQL...")
    df = pd.read_sql(query, engine)

    print(f"Rows loaded: {len(df):,}")

    # Aggregate to route-carrier-month level
    model_df = (
        df.groupby(
            [
                "year",
                "month",
                "quarter",
                "us_gateway_airport",
                "foreign_airport",
                "carrier",
                "operation_type",
                "is_peak_travel_month",
            ],
            as_index=False,
        )
        .agg(
            total_departures=("total_departures", "sum"),
            scheduled_departures=("scheduled_departures", "sum"),
            charter_departures=("charter_departures", "sum"),
            avg_scheduled_share=("scheduled_share", "mean"),
            avg_charter_share=("charter_share", "mean"),
            avg_congestion_score=("congestion_proxy_score", "mean"),
            avg_reliability_score=("route_reliability_proxy_score", "mean"),
        )
    )

    # Add route identifier
    model_df["airport_pair"] = (
        model_df["us_gateway_airport"]
        + "_TO_"
        + model_df["foreign_airport"]
    )

    # Log transform volume to reduce skew
    model_df["log_total_departures"] = np.log1p(model_df["total_departures"])

    # Carrier monthly volume
    carrier_monthly_volume = (
        model_df.groupby(["carrier", "year", "month"])["total_departures"]
        .sum()
        .reset_index()
        .rename(columns={"total_departures": "carrier_monthly_departures"})
    )

    model_df = model_df.merge(
        carrier_monthly_volume,
        on=["carrier", "year", "month"],
        how="left",
    )

    # Airport monthly volume
    airport_monthly_volume = (
        model_df.groupby(["us_gateway_airport", "year", "month"])["total_departures"]
        .sum()
        .reset_index()
        .rename(columns={"total_departures": "airport_monthly_departures"})
    )

    model_df = model_df.merge(
        airport_monthly_volume,
        on=["us_gateway_airport", "year", "month"],
        how="left",
    )

    # Route monthly volume
    route_monthly_volume = (
        model_df.groupby(["airport_pair", "year", "month"])["total_departures"]
        .sum()
        .reset_index()
        .rename(columns={"total_departures": "route_monthly_departures"})
    )

    model_df = model_df.merge(
        route_monthly_volume,
        on=["airport_pair", "year", "month"],
        how="left",
    )

    # Create proxy delay-risk score
    # Higher score means greater expected operational stress.
    model_df["delay_risk_proxy_score"] = (
        model_df["avg_congestion_score"] * 12
        + model_df["is_peak_travel_month"] * 10
        + model_df["avg_charter_share"] * 15
        + np.log1p(model_df["airport_monthly_departures"]) * 3
        + np.log1p(model_df["route_monthly_departures"]) * 2
        - model_df["avg_scheduled_share"] * 8
        - model_df["avg_reliability_score"] * 0.25
    )

    # Create binary target:
    # Top 30% highest proxy-risk observations are labeled as high delay risk.
    threshold = model_df["delay_risk_proxy_score"].quantile(0.70)
    model_df["high_delay_risk"] = (
        model_df["delay_risk_proxy_score"] >= threshold
    ).astype(int)

    print("Proxy label distribution:")
    print(model_df["high_delay_risk"].value_counts(normalize=True))

    model_df.to_csv(OUTPUT_PATH, index=False)

    print(f"Model dataset saved to: {OUTPUT_PATH}")
    print(f"Final shape: {model_df.shape}")


if __name__ == "__main__":
    main()