WITH base AS (

    SELECT *
    FROM {{ ref('stg_international_departures') }}

)

SELECT
    airport_pair,
    us_gateway_airport,
    foreign_airport,
    carrier,
    SUM(total_departures) AS total_departures,
    SUM(scheduled_departures) AS scheduled_departures,
    SUM(charter_departures) AS charter_departures,
    ROUND(AVG(scheduled_share), 4) AS avg_scheduled_share,
    ROUND(AVG(charter_share), 4) AS avg_charter_share,
    ROUND(AVG(congestion_proxy_score), 2) AS avg_congestion_score,
    ROUND(AVG(route_reliability_proxy_score), 2) AS reliability_proxy_score,
    COUNT(DISTINCT year) AS years_active,
    COUNT(DISTINCT month) AS months_active
FROM base
GROUP BY
    airport_pair,
    us_gateway_airport,
    foreign_airport,
    carrier
HAVING SUM(total_departures) >= 100