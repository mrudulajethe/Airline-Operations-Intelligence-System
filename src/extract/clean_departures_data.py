import os
import pandas as pd
import numpy as np


RAW_DATA_PATH = "data/raw/International_Report_Departures_20260426.csv"
PROCESSED_DATA_PATH = "data/processed/cleaned_international_departures.csv"
SAMPLE_DATA_PATH = "data/sample/sample_international_departures.csv"


def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardizes column names to snake_case for easier SQL, dbt, and Python usage.
    """
    df = df.rename(
        columns={
            "data_dte": "data_date",
            "Year": "year",
            "Month": "month",
            "usg_apt_id": "us_gateway_airport_id",
            "usg_apt": "us_gateway_airport",
            "usg_wac": "us_gateway_world_area_code",
            "fg_apt_id": "foreign_airport_id",
            "fg_apt": "foreign_airport",
            "fg_wac": "foreign_world_area_code",
            "airlineid": "airline_id",
            "carrier": "carrier",
            "carriergroup": "carrier_group",
            "type": "operation_type",
            "Scheduled": "scheduled_departures",
            "Charter": "charter_departures",
            "Total": "total_departures",
        }
    )

    return df


def clean_chunk(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans and enriches one chunk of the raw departures data.
    """

    df = standardize_columns(df)

    # Convert date
    df["data_date"] = pd.to_datetime(df["data_date"], errors="coerce")

    # Convert numeric fields
    numeric_columns = [
        "year",
        "month",
        "us_gateway_airport_id",
        "us_gateway_world_area_code",
        "foreign_airport_id",
        "foreign_world_area_code",
        "airline_id",
        "carrier_group",
        "scheduled_departures",
        "charter_departures",
        "total_departures",
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Standardize text fields
    text_columns = [
        "us_gateway_airport",
        "foreign_airport",
        "carrier",
        "operation_type",
    ]

    for col in text_columns:
        df[col] = df[col].astype(str).str.strip().str.upper()

    # Remove rows without core route fields
    df = df.dropna(
        subset=[
            "data_date",
            "year",
            "month",
            "us_gateway_airport",
            "foreign_airport",
            "carrier",
            "total_departures",
        ]
    )

    # Create route and airport-pair features
    df["route_id"] = (
        df["us_gateway_airport"]
        + "_TO_"
        + df["foreign_airport"]
        + "_"
        + df["carrier"]
    )

    df["airport_pair"] = (
        df["us_gateway_airport"]
        + "_TO_"
        + df["foreign_airport"]
    )

    # Scheduled share and charter share
    df["scheduled_share"] = np.where(
        df["total_departures"] > 0,
        df["scheduled_departures"] / df["total_departures"],
        0,
    )

    df["charter_share"] = np.where(
        df["total_departures"] > 0,
        df["charter_departures"] / df["total_departures"],
        0,
    )

    # Month name for dashboards
    df["month_name"] = df["data_date"].dt.month_name()

    # Quarter
    df["quarter"] = df["data_date"].dt.quarter

    # Operational volume category
    df["departure_volume_category"] = pd.cut(
        df["total_departures"],
        bins=[-1, 10, 50, 150, 500, float("inf")],
        labels=[
            "Very Low",
            "Low",
            "Medium",
            "High",
            "Very High",
        ],
    )

    # Congestion proxy score based on monthly total departures
    df["congestion_proxy_score"] = np.select(
        [
            df["total_departures"] >= 500,
            df["total_departures"] >= 150,
            df["total_departures"] >= 50,
            df["total_departures"] >= 10,
        ],
        [5, 4, 3, 2],
        default=1,
    )

    # Peak travel flag: summer and December
    df["is_peak_travel_month"] = df["month"].isin([6, 7, 8, 12]).astype(int)

    # Route reliability proxy:
    # Since this dataset does not have delays yet, reliability is based on consistency and scheduled service share.
    df["route_reliability_proxy_score"] = (
        100
        - (df["charter_share"] * 20)
        - (df["congestion_proxy_score"] * 5)
        + (df["scheduled_share"] * 10)
    )

    df["route_reliability_proxy_score"] = df[
        "route_reliability_proxy_score"
    ].clip(lower=0, upper=100)

    return df


def main():
    os.makedirs("data/processed", exist_ok=True)
    os.makedirs("data/sample", exist_ok=True)

    print("Starting data cleaning pipeline...")

    chunks = []
    chunk_size = 100_000

    for i, chunk in enumerate(pd.read_csv(RAW_DATA_PATH, chunksize=chunk_size)):
        print(f"Processing chunk {i + 1}...")
        cleaned_chunk = clean_chunk(chunk)
        chunks.append(cleaned_chunk)

    cleaned_df = pd.concat(chunks, ignore_index=True)

    print("Saving cleaned dataset...")
    cleaned_df.to_csv(PROCESSED_DATA_PATH, index=False)

    print("Saving sample dataset...")
    cleaned_df.sample(
        min(5000, len(cleaned_df)),
        random_state=42
    ).to_csv(SAMPLE_DATA_PATH, index=False)

    print("Data cleaning complete.")
    print(f"Rows processed: {len(cleaned_df):,}")
    print(f"Columns created: {len(cleaned_df.columns)}")
    print(f"Processed file saved to: {PROCESSED_DATA_PATH}")
    print(f"Sample file saved to: {SAMPLE_DATA_PATH}")

    print("\nPreview:")
    print(cleaned_df.head())


if __name__ == "__main__":
    main()