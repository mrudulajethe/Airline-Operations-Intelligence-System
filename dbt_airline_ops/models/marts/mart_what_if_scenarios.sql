WITH base AS (

    SELECT *
    FROM {{ ref('stg_international_departures') }}

),

scenario_base AS (

    SELECT
        airport_pair,
        carrier,
        us_gateway_airport,
        foreign_airport,
        year,
        month,
        quarter,
        operation_type,
        SUM(total_departures) AS total_departures,
        SUM(scheduled_departures) AS scheduled_departures,
        SUM(charter_departures) AS charter_departures,
        ROUND(AVG(scheduled_share), 4) AS avg_scheduled_share,
        ROUND(AVG(charter_share), 4) AS avg_charter_share,
        ROUND(AVG(congestion_proxy_score), 2) AS avg_congestion_score,
        ROUND(AVG(route_reliability_proxy_score), 2) AS avg_reliability_score,
        MAX(is_peak_travel_month) AS is_peak_travel_month
    FROM base
    GROUP BY
        airport_pair,
        carrier,
        us_gateway_airport,
        foreign_airport,
        year,
        month,
        quarter,
        operation_type
)

SELECT
    *,
    GREATEST(avg_reliability_score - 15, 0) AS storm_day_reliability_estimate,
    GREATEST(avg_reliability_score - 10, 0) AS peak_day_reliability_estimate,
    GREATEST(avg_reliability_score - 25, 0) AS storm_peak_day_reliability_estimate
FROM scenario_base
WHERE total_departures >= 50