WITH base AS (

    SELECT *
    FROM {{ ref('stg_international_departures') }}

)

SELECT
    carrier,
    year,
    month,
    month_name,
    SUM(total_departures) AS total_departures,
    SUM(scheduled_departures) AS scheduled_departures,
    SUM(charter_departures) AS charter_departures,
    ROUND(AVG(scheduled_share), 4) AS avg_scheduled_share,
    ROUND(AVG(charter_share), 4) AS avg_charter_share,
    ROUND(AVG(route_reliability_proxy_score), 2) AS avg_reliability_proxy_score,
    COUNT(DISTINCT airport_pair) AS active_routes,
    COUNT(DISTINCT us_gateway_airport) AS active_us_airports,
    COUNT(DISTINCT foreign_airport) AS active_foreign_airports
FROM base
GROUP BY
    carrier,
    year,
    month,
    month_name