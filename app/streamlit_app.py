import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

from src.utils.db import get_engine
from src.models.model_utils import (
    apply_scenario_adjustments,
    get_recommendation,
    load_delay_risk_model,
    predict_single_scenario,
)


st.set_page_config(
    page_title="Airline Operations Intelligence",
    layout="wide",
)


@st.cache_resource
def get_db_engine():
    return get_engine()


@st.cache_resource
def get_xgboost_model():
    return load_delay_risk_model()


@st.cache_data(ttl=600)
def load_query(query: str) -> pd.DataFrame:
    engine = get_db_engine()
    return pd.read_sql(query, engine)


def format_number(value):
    if value is None:
        return "0"

    value = float(value)

    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if value >= 1_000:
        return f"{value / 1_000:.1f}K"

    return f"{value:,.0f}"


def build_filter_clause(
    selected_years=None,
    selected_carriers=None,
    selected_airports=None,
):
    filters = []

    if selected_years:
        year_values = ",".join(str(int(y)) for y in selected_years)
        filters.append(f"year IN ({year_values})")

    if selected_carriers:
        carrier_values = ",".join(
            "'" + c.replace("'", "''") + "'" for c in selected_carriers
        )
        filters.append(f"carrier IN ({carrier_values})")

    if selected_airports:
        airport_values = ",".join(
            "'" + a.replace("'", "''") + "'" for a in selected_airports
        )
        filters.append(f"us_gateway_airport IN ({airport_values})")

    if filters:
        return "WHERE " + " AND ".join(filters)

    return ""


st.title("Airline Operations Intelligence System")

st.caption(
    "Operational analytics dashboard for international airline departures, "
    "airport congestion, carrier trends, route reliability, and scenario-based delay-risk analysis."
)


# ============================================================
# Dataset Summary
# ============================================================

date_range_query = """
SELECT
    MIN(data_date) AS min_date,
    MAX(data_date) AS max_date,
    COUNT(*) AS row_count,
    SUM(total_departures) AS total_departures,
    COUNT(DISTINCT carrier) AS carrier_count,
    COUNT(DISTINCT us_gateway_airport) AS us_airport_count,
    COUNT(DISTINCT foreign_airport) AS foreign_airport_count,
    COUNT(DISTINCT airport_pair) AS route_count
FROM international_departures;
"""

summary_df = load_query(date_range_query)

min_date = summary_df.loc[0, "min_date"]
max_date = summary_df.loc[0, "max_date"]
row_count = int(summary_df.loc[0, "row_count"] or 0)


# ============================================================
# Sidebar Filters
# ============================================================

st.sidebar.header("Filters")

year_query = """
SELECT DISTINCT year
FROM international_departures
WHERE year IS NOT NULL
ORDER BY year;
"""

carrier_query = """
SELECT DISTINCT carrier
FROM international_departures
WHERE carrier IS NOT NULL
ORDER BY carrier;
"""

airport_query = """
SELECT DISTINCT us_gateway_airport
FROM international_departures
WHERE us_gateway_airport IS NOT NULL
ORDER BY us_gateway_airport;
"""

years = load_query(year_query)["year"].dropna().astype(int).tolist()
carriers = load_query(carrier_query)["carrier"].dropna().tolist()
airports = load_query(airport_query)["us_gateway_airport"].dropna().tolist()

selected_years = st.sidebar.multiselect(
    "Select year(s)",
    options=years,
    default=years[-3:] if len(years) >= 3 else years,
    key="sidebar_year_filter",
)

selected_carriers = st.sidebar.multiselect(
    "Select carrier(s)",
    options=carriers,
    default=[],
    key="sidebar_carrier_filter",
)

selected_airports = st.sidebar.multiselect(
    "Select U.S. gateway airport(s)",
    options=airports,
    default=[],
    key="sidebar_airport_filter",
)

filter_clause = build_filter_clause(
    selected_years=selected_years,
    selected_carriers=selected_carriers,
    selected_airports=selected_airports,
)


# ============================================================
# Executive Overview KPIs
# ============================================================

filtered_summary_query = f"""
SELECT
    COUNT(*) AS row_count,
    SUM(total_departures) AS total_departures,
    COUNT(DISTINCT carrier) AS carrier_count,
    COUNT(DISTINCT us_gateway_airport) AS us_airport_count,
    COUNT(DISTINCT foreign_airport) AS foreign_airport_count,
    COUNT(DISTINCT airport_pair) AS route_count,
    ROUND(AVG(congestion_proxy_score), 2) AS avg_congestion_score,
    ROUND(AVG(route_reliability_proxy_score), 2) AS avg_reliability_score
FROM international_departures
{filter_clause};
"""

filtered_summary = load_query(filtered_summary_query)

st.subheader("Executive Overview")

kpi1, kpi2, kpi3, kpi4 = st.columns(4)

kpi1.metric(
    "Total Departures",
    format_number(filtered_summary.loc[0, "total_departures"]),
)

kpi2.metric(
    "Active Carriers",
    format_number(filtered_summary.loc[0, "carrier_count"]),
)

kpi3.metric(
    "Airport Pairs",
    format_number(filtered_summary.loc[0, "route_count"]),
)

kpi4.metric(
    "Avg Reliability Proxy",
    f"{float(filtered_summary.loc[0, 'avg_reliability_score'] or 0):.1f}/100",
)

st.caption(f"Dataset coverage: {min_date} to {max_date} | Raw rows: {row_count:,}")


# ============================================================
# Monthly Departure Trends
# ============================================================

st.subheader("Monthly Departure Trends")

monthly_query = f"""
SELECT
    year,
    month,
    month_name,
    SUM(total_departures) AS total_departures,
    SUM(scheduled_departures) AS scheduled_departures,
    SUM(charter_departures) AS charter_departures
FROM international_departures
{filter_clause}
GROUP BY year, month, month_name
ORDER BY year, month;
"""

monthly_df = load_query(monthly_query)

if not monthly_df.empty:
    monthly_df["year_month"] = (
        monthly_df["year"].astype(str)
        + "-"
        + monthly_df["month"].astype(str).str.zfill(2)
    )

    fig_monthly = px.line(
        monthly_df,
        x="year_month",
        y="total_departures",
        markers=True,
        title="Total International Departures Over Time",
    )

    fig_monthly.update_layout(
        xaxis_title="Month",
        yaxis_title="Total Departures",
    )

    st.plotly_chart(fig_monthly, use_container_width=True)
else:
    st.warning("No monthly trend data available for the selected filters.")


# ============================================================
# Airport Congestion and Carrier Performance
# ============================================================

left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Top U.S. Gateway Airports")

    top_airports_query = f"""
    SELECT
        us_gateway_airport,
        SUM(total_departures) AS total_departures,
        ROUND(AVG(congestion_proxy_score), 2) AS avg_congestion_score
    FROM international_departures
    {filter_clause}
    GROUP BY us_gateway_airport
    ORDER BY total_departures DESC
    LIMIT 15;
    """

    top_airports_df = load_query(top_airports_query)

    if not top_airports_df.empty:
        fig_airports = px.bar(
            top_airports_df,
            x="total_departures",
            y="us_gateway_airport",
            orientation="h",
            title="Top Airports by Departure Volume",
            hover_data=["avg_congestion_score"],
        )

        fig_airports.update_layout(
            yaxis={"categoryorder": "total ascending"},
            xaxis_title="Total Departures",
            yaxis_title="U.S. Gateway Airport",
        )

        st.plotly_chart(fig_airports, use_container_width=True)
    else:
        st.warning("No airport data available.")

with right_col:
    st.subheader("Top Carriers")

    top_carriers_query = f"""
    SELECT
        carrier,
        SUM(total_departures) AS total_departures,
        ROUND(AVG(route_reliability_proxy_score), 2) AS avg_reliability_score
    FROM international_departures
    {filter_clause}
    GROUP BY carrier
    ORDER BY total_departures DESC
    LIMIT 15;
    """

    top_carriers_df = load_query(top_carriers_query)

    if not top_carriers_df.empty:
        fig_carriers = px.bar(
            top_carriers_df,
            x="total_departures",
            y="carrier",
            orientation="h",
            title="Top Carriers by Departure Volume",
            hover_data=["avg_reliability_score"],
        )

        fig_carriers.update_layout(
            yaxis={"categoryorder": "total ascending"},
            xaxis_title="Total Departures",
            yaxis_title="Carrier",
        )

        st.plotly_chart(fig_carriers, use_container_width=True)
    else:
        st.warning("No carrier data available.")


# ============================================================
# Route Reliability Ranking
# ============================================================

st.subheader("Route Reliability Ranking")

route_query = f"""
SELECT
    airport_pair,
    carrier,
    SUM(total_departures) AS total_departures,
    ROUND(AVG(scheduled_share), 4) AS avg_scheduled_share,
    ROUND(AVG(charter_share), 4) AS avg_charter_share,
    ROUND(AVG(congestion_proxy_score), 2) AS avg_congestion_score,
    ROUND(AVG(route_reliability_proxy_score), 2) AS reliability_proxy_score
FROM international_departures
{filter_clause}
GROUP BY airport_pair, carrier
HAVING SUM(total_departures) >= 100
ORDER BY reliability_proxy_score DESC, total_departures DESC
LIMIT 50;
"""

route_df = load_query(route_query)

if not route_df.empty:
    st.dataframe(
        route_df,
        use_container_width=True,
        hide_index=True,
    )
else:
    st.warning("No route reliability data available for the selected filters.")


# ============================================================
# Airport Congestion Heatmap
# ============================================================

st.subheader("Airport Congestion Heatmap")

heatmap_query = f"""
SELECT
    us_gateway_airport,
    month,
    SUM(total_departures) AS total_departures
FROM international_departures
{filter_clause}
GROUP BY us_gateway_airport, month
ORDER BY us_gateway_airport, month;
"""

heatmap_df = load_query(heatmap_query)

if not heatmap_df.empty:
    heatmap_pivot = heatmap_df.pivot_table(
        index="us_gateway_airport",
        columns="month",
        values="total_departures",
        aggfunc="sum",
        fill_value=0,
    )

    fig_heatmap = px.imshow(
        heatmap_pivot,
        aspect="auto",
        title="Airport Monthly Departure Heatmap",
        labels=dict(
            x="Month",
            y="U.S. Gateway Airport",
            color="Departures",
        ),
    )

    st.plotly_chart(fig_heatmap, use_container_width=True)
else:
    st.warning("No heatmap data available.")


# ============================================================
# What-If Scenario Analysis with XGBoost
# ============================================================

st.subheader("What-If Scenario Analysis with XGBoost")

scenario_query = f"""
SELECT
    year,
    month,
    quarter,
    airport_pair,
    carrier,
    us_gateway_airport,
    foreign_airport,
    operation_type,
    SUM(total_departures) AS total_departures,
    SUM(scheduled_departures) AS scheduled_departures,
    SUM(charter_departures) AS charter_departures,
    ROUND(AVG(scheduled_share), 4) AS avg_scheduled_share,
    ROUND(AVG(charter_share), 4) AS avg_charter_share,
    ROUND(AVG(congestion_proxy_score), 2) AS avg_congestion_score,
    ROUND(AVG(route_reliability_proxy_score), 2) AS avg_reliability_score,
    MAX(is_peak_travel_month) AS is_peak_travel_month
FROM international_departures
{filter_clause}
GROUP BY
    year,
    month,
    quarter,
    airport_pair,
    carrier,
    us_gateway_airport,
    foreign_airport,
    operation_type
HAVING SUM(total_departures) >= 50
ORDER BY total_departures DESC
LIMIT 1000;
"""

scenario_df = load_query(scenario_query)

if not scenario_df.empty:
    scenario_df["log_total_departures"] = np.log1p(
        scenario_df["total_departures"]
    )

    scenario_df["carrier_monthly_departures"] = scenario_df.groupby(
        ["carrier", "year", "month"]
    )["total_departures"].transform("sum")

    scenario_df["airport_monthly_departures"] = scenario_df.groupby(
        ["us_gateway_airport", "year", "month"]
    )["total_departures"].transform("sum")

    scenario_df["route_monthly_departures"] = scenario_df.groupby(
        ["airport_pair", "year", "month"]
    )["total_departures"].transform("sum")

    model_feature_columns = [
        "year",
        "month",
        "quarter",
        "us_gateway_airport",
        "foreign_airport",
        "carrier",
        "operation_type",
        "total_departures",
        "scheduled_departures",
        "charter_departures",
        "avg_scheduled_share",
        "avg_charter_share",
        "avg_congestion_score",
        "avg_reliability_score",
        "is_peak_travel_month",
        "log_total_departures",
        "carrier_monthly_departures",
        "airport_monthly_departures",
        "route_monthly_departures",
    ]

    try:
        model = get_xgboost_model()

        scenario_left, scenario_right = st.columns([1, 2])

        with scenario_left:
            selected_route = st.selectbox(
                "Select route for model scenario",
                options=scenario_df["airport_pair"].drop_duplicates().tolist(),
                key="model_scenario_route_selectbox",
            )

            route_subset = scenario_df[
                scenario_df["airport_pair"] == selected_route
            ]

            selected_scenario_carrier = st.selectbox(
                "Select carrier for model scenario",
                options=route_subset["carrier"].drop_duplicates().tolist(),
                key="model_scenario_carrier_selectbox",
            )

            carrier_subset = route_subset[
                route_subset["carrier"] == selected_scenario_carrier
            ]

            year_month_options = (
                carrier_subset["year"].astype(str)
                + "-"
                + carrier_subset["month"].astype(str).str.zfill(2)
            ).drop_duplicates().tolist()

            selected_year_month = st.selectbox(
                "Select year-month",
                options=year_month_options,
                key="model_scenario_year_month_selectbox",
            )

            scenario_type = st.selectbox(
                "Select operational scenario",
                options=[
                    "Normal Operations",
                    "Storm Day",
                    "Peak Travel Day",
                    "Storm + Peak Travel Day",
                ],
                key="model_scenario_type_selectbox",
            )

        selected_year = int(selected_year_month.split("-")[0])
        selected_month = int(selected_year_month.split("-")[1])

        selected_record = carrier_subset[
            (carrier_subset["year"] == selected_year)
            & (carrier_subset["month"] == selected_month)
        ].iloc[0]

        baseline_input = selected_record[model_feature_columns].to_dict()

        scenario_input = apply_scenario_adjustments(
            baseline_input,
            scenario_type,
        )

        baseline_prediction = predict_single_scenario(
            model,
            baseline_input,
        )

        scenario_prediction = predict_single_scenario(
            model,
            scenario_input,
        )

        probability_change = (
            scenario_prediction["probability"]
            - baseline_prediction["probability"]
        )

        recommendation = get_recommendation(
            scenario_prediction["risk_level"],
            scenario_type,
        )

        with scenario_right:
            st.markdown("### Model Scenario Output")

            m1, m2, m3 = st.columns(3)

            m1.metric(
                "Baseline Delay-Risk Probability",
                f"{baseline_prediction['probability']:.1%}",
            )

            m2.metric(
                "Scenario Delay-Risk Probability",
                f"{scenario_prediction['probability']:.1%}",
                delta=f"{probability_change:.1%}",
            )

            m3.metric(
                "Scenario Risk Level",
                scenario_prediction["risk_level"],
            )

            st.write(f"**Route:** {selected_route}")
            st.write(f"**Carrier:** {selected_scenario_carrier}")
            st.write(f"**Selected period:** {selected_year_month}")
            st.write(f"**Scenario:** {scenario_type}")

            st.markdown("#### Operational Recommendation")
            st.info(recommendation)

            comparison_df = pd.DataFrame(
                [
                    {
                        "Metric": "Congestion Score",
                        "Baseline": baseline_input["avg_congestion_score"],
                        "Scenario": scenario_input["avg_congestion_score"],
                    },
                    {
                        "Metric": "Reliability Score",
                        "Baseline": baseline_input["avg_reliability_score"],
                        "Scenario": scenario_input["avg_reliability_score"],
                    },
                    {
                        "Metric": "Airport Monthly Departures",
                        "Baseline": baseline_input[
                            "airport_monthly_departures"
                        ],
                        "Scenario": scenario_input[
                            "airport_monthly_departures"
                        ],
                    },
                    {
                        "Metric": "Route Monthly Departures",
                        "Baseline": baseline_input[
                            "route_monthly_departures"
                        ],
                        "Scenario": scenario_input[
                            "route_monthly_departures"
                        ],
                    },
                ]
            )

            st.dataframe(
                comparison_df,
                use_container_width=True,
                hide_index=True,
            )

            st.caption(
                "Model note: This is a proxy delay-risk model trained from operational features "
                "in the DOT international departures data. It does not yet use true arrival delay "
                "minutes or BTS delay-cause labels."
            )

    except FileNotFoundError as error:
        st.error(str(error))
        st.warning(
            "Train the model first using: "
            "python -m src.models.train_xgboost_delay_proxy"
        )

else:
    st.warning("No scenario data available for the selected filters.")


# ============================================================
# Footer
# ============================================================

st.divider()

st.markdown(
    """
    **Project note:** This dashboard currently uses the DOT International Report Departures dataset.
    The current XGBoost model predicts proxy delay risk based on operational pressure signals such as
    airport volume, route volume, carrier activity, scheduled share, charter share, peak travel months,
    congestion score, and reliability score.

    True delay-category decomposition for weather, carrier, NAS, security, and late aircraft will be added
    later using BTS on-time performance delay-cause data.
    """
)