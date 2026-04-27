WITH source_data AS (

    SELECT
        data_date,
        year,
        month,
        us_gateway_airport_id,
        us_gateway_airport,
        us_gateway_world_area_code,
        foreign_airport_id,
        foreign_airport,
        foreign_world_area_code,
        airline_id,
        carrier,
        carrier_group,
        operation_type,
        scheduled_departures,
        charter_departures,
        total_departures,
        route_id,
        airport_pair,
        scheduled_share,
        charter_share,
        month_name,
        quarter,
        departure_volume_category,
        congestion_proxy_score,
        is_peak_travel_month,
        route_reliability_proxy_score
    FROM {{ source('airline_ops', 'international_departures') }}

)

SELECT *
FROM source_data
WHERE total_departures IS NOT NULL
  AND total_departures > 0