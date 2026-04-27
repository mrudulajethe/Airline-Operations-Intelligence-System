import joblib
import pandas as pd


MODEL_PATH = "models/xgboost_delay_risk_proxy_model.joblib"


def predict_delay_risk(input_data: dict) -> dict:
    """
    Predicts delay-risk probability for a single airline route scenario.
    """

    model = joblib.load(MODEL_PATH)

    input_df = pd.DataFrame([input_data])

    probability = model.predict_proba(input_df)[0, 1]
    prediction = model.predict(input_df)[0]

    if probability >= 0.70:
        risk_level = "High Risk"
    elif probability >= 0.40:
        risk_level = "Medium Risk"
    else:
        risk_level = "Low Risk"

    return {
        "high_delay_risk_prediction": int(prediction),
        "delay_risk_probability": round(float(probability), 4),
        "risk_level": risk_level,
    }


def main():
    sample_input = {
        "year": 2025,
        "month": 7,
        "quarter": 3,
        "us_gateway_airport": "DFW",
        "foreign_airport": "CUN",
        "carrier": "AA",
        "operation_type": "PASSENGERS",
        "total_departures": 120,
        "scheduled_departures": 115,
        "charter_departures": 5,
        "avg_scheduled_share": 0.95,
        "avg_charter_share": 0.05,
        "avg_congestion_score": 4.0,
        "avg_reliability_score": 75.0,
        "is_peak_travel_month": 1,
        "log_total_departures": 4.7958,
        "carrier_monthly_departures": 25000,
        "airport_monthly_departures": 8000,
        "route_monthly_departures": 120,
    }

    result = predict_delay_risk(sample_input)

    print("Sample Prediction:")
    print(result)


if __name__ == "__main__":
    main()