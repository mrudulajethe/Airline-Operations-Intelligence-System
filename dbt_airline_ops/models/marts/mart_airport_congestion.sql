WITH base AS (

    SELECT *
    FROM {{ ref('stg_international_departures') }}

),

airport_monthly AS (

    SELECT
        us_gateway_airport,
        year,
        month,
        month_name,
        SUM(total_departures) AS total_departures,
        SUM(scheduled_departures) AS scheduled_departures,
        SUM(charter_departures) AS charter_departures,
        ROUND(AVG(congestion_proxy_score), 2) AS avg_congestion_score,
        COUNT(DISTINCT carrier) AS active_carriers,
        COUNT(DISTINCT airport_pair) AS active_routes
    FROM base
    GROUP BY
        us_gateway_airport,
        year,
        month,
        month_name

)

SELECT
    *,
    CASE
        WHEN total_departures >= 10000 THEN 'Severe Congestion'
        WHEN total_departures >= 5000 THEN 'High Congestion'
        WHEN total_departures >= 2000 THEN 'Moderate Congestion'
        ELSE 'Low Congestion'
    END AS congestion_level
FROM airport_monthly