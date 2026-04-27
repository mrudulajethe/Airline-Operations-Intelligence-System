WITH base AS (

    SELECT *
    FROM {{ ref('stg_international_departures') }}

)

SELECT
    year,
    month,
    month_name,
    SUM(total_departures) AS total_departures,
    SUM(scheduled_departures) AS scheduled_departures,
    SUM(charter_departures) AS charter_departures,
    COUNT(DISTINCT carrier) AS active_carriers,
    COUNT(DISTINCT us_gateway_airport) AS active_us_airports,
    COUNT(DISTINCT foreign_airport) AS active_foreign_airports,
    COUNT(DISTINCT airport_pair) AS active_routes,
    MAX(is_peak_travel_month) AS is_peak_travel_month
FROM base
GROUP BY
    year,
    month,
    month_name