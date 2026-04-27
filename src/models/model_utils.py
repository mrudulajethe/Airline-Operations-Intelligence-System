from pathlib import Path

import joblib
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = PROJECT_ROOT / "models" / "xgboost_delay_risk_proxy_model.joblib"


def load_delay_risk_model():
    """
    Loads the trained XGBoost delay-risk proxy model.
    """
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model file not found at {MODEL_PATH}. "
            "Run: python -m src.models.train_xgboost_delay_proxy"
        )

    return joblib.load(MODEL_PATH)


def classify_risk(probability: float) -> str:
    """
    Converts delay-risk probability into a readable risk level.
    """
    if probability >= 0.70:
        return "High Risk"
    if probability >= 0.40:
        return "Medium Risk"
    return "Low Risk"


def get_recommendation(risk_level: str, scenario_type: str) -> str:
    """
    Generates a simple operations recommendation based on risk level and scenario.
    """
    if risk_level == "High Risk":
        if "Storm" in scenario_type:
            return (
                "High operational risk detected. Consider increasing turnaround buffers, "
                "monitoring inbound aircraft availability, and preparing recovery plans for affected routes."
            )
        if "Peak" in scenario_type:
            return (
                "High peak-period risk detected. Consider staffing adjustments, gate planning, "
                "and proactive customer communication for high-volume routes."
            )
        return (
            "High delay-risk route. Review airport congestion, carrier performance, and route volume trends."
        )

    if risk_level == "Medium Risk":
        return (
            "Moderate risk detected. Monitor this route closely and consider buffer adjustments during busy periods."
        )

    return (
        "Low operational risk under the selected scenario. Continue standard monitoring."
    )


def apply_scenario_adjustments(input_row: dict, scenario_type: str) -> dict:
    """
    Modifies model input features to simulate storm or peak travel conditions.

    This does not claim to be a meteorological model.
    It is a scenario stress-test over operational risk features.
    """
    adjusted = input_row.copy()

    if scenario_type == "Normal Operations":
        return adjusted

    if scenario_type == "Storm Day":
        adjusted["avg_congestion_score"] = min(
            5.0,
            adjusted["avg_congestion_score"] + 1.0,
        )
        adjusted["avg_reliability_score"] = max(
            0.0,
            adjusted["avg_reliability_score"] - 15.0,
        )

    elif scenario_type == "Peak Travel Day":
        adjusted["is_peak_travel_month"] = 1
        adjusted["airport_monthly_departures"] = adjusted["airport_monthly_departures"] * 1.15
        adjusted["route_monthly_departures"] = adjusted["route_monthly_departures"] * 1.10
        adjusted["avg_reliability_score"] = max(
            0.0,
            adjusted["avg_reliability_score"] - 10.0,
        )

    elif scenario_type == "Storm + Peak Travel Day":
        adjusted["is_peak_travel_month"] = 1
        adjusted["avg_congestion_score"] = min(
            5.0,
            adjusted["avg_congestion_score"] + 1.25,
        )
        adjusted["airport_monthly_departures"] = adjusted["airport_monthly_departures"] * 1.20
        adjusted["route_monthly_departures"] = adjusted["route_monthly_departures"] * 1.15
        adjusted["avg_reliability_score"] = max(
            0.0,
            adjusted["avg_reliability_score"] - 25.0,
        )

    return adjusted


def predict_single_scenario(model, input_row: dict) -> dict:
    """
    Runs a single prediction using the trained model.
    """
    input_df = pd.DataFrame([input_row])

    probability = float(model.predict_proba(input_df)[0, 1])
    prediction = int(model.predict(input_df)[0])
    risk_level = classify_risk(probability)

    return {
        "prediction": prediction,
        "probability": probability,
        "risk_level": risk_level,
    }