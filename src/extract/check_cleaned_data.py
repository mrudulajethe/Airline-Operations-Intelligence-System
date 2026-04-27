import pandas as pd


DATA_PATH = "data/processed/cleaned_international_departures.csv"


def main():
    df = pd.read_csv(DATA_PATH)

    print("Dataset shape:")
    print(df.shape)

    print("\nColumns:")
    print(df.columns.tolist())

    print("\nMissing values:")
    print(df.isna().sum())

    print("\nTop 10 U.S. gateway airports by total departures:")
    print(
        df.groupby("us_gateway_airport")["total_departures"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    print("\nTop 10 carriers by total departures:")
    print(
        df.groupby("carrier")["total_departures"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    print("\nTop 10 airport pairs by total departures:")
    print(
        df.groupby("airport_pair")["total_departures"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    print("\nDate range:")
    print(df["data_date"].min(), "to", df["data_date"].max())


if __name__ == "__main__":
    main()