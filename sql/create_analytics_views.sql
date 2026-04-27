DROP VIEW IF EXISTS vw_monthly_departure_trends;
DROP VIEW IF EXISTS vw_airport_congestion;
DROP VIEW IF EXISTS vw_carrier_performance;
DROP VIEW IF EXISTS vw_route_reliability;
DROP VIEW IF EXISTS vw_airport_heatmap;
DROP VIEW IF EXISTS vw_what_if_scenarios;


CREATE VIEW vw_monthly_departure_trends AS
SELECT
    year,
    month,
    month_name,
    SUM(total_departures) AS total_departures,
    SUM(scheduled_departures) AS scheduled_departures,
    SUM(charter_departures) AS charter_departures,
    COUNT(DISTINCT carrier) AS active_carriers,
    COUNT(DISTINCT airport_pair) AS active_routes
FROM international_departures
GROUP BY year, month, month_name;


CREATE VIEW vw_airport_congestion AS
SELECT
    us_gateway_airport,
    year,
    month,
    SUM(total_departures) AS total_departures,
    ROUND(AVG(congestion_proxy_score), 2) AS avg_congestion_proxy_score,
    CASE
        WHEN SUM(total_departures) >= 10000 THEN 'Severe Congestion'
        WHEN SUM(total_departures) >= 5000 THEN 'High Congestion'
        WHEN SUM(total_departures) >= 2000 THEN 'Moderate Congestion'
        ELSE 'Low Congestion'
    END AS congestion_level
FROM international_departures
GROUP BY us_gateway_airport, year, month;


CREATE VIEW vw_carrier_performance AS
SELECT
    carrier,
    year,
    month,
    SUM(total_departures) AS total_departures,
    SUM(scheduled_departures) AS scheduled_departures,
    SUM(charter_departures) AS charter_departures,
    ROUND(AVG(scheduled_share), 4) AS avg_scheduled_share,
    ROUND(AVG(charter_share), 4) AS avg_charter_share,
    ROUND(AVG(route_reliability_proxy_score), 2) AS avg_reliability_proxy_score
FROM international_departures
GROUP BY carrier, year, month;


CREATE VIEW vw_route_reliability AS
SELECT
    airport_pair,
    us_gateway_airport,
    foreign_airport,
    carrier,
    SUM(total_departures) AS total_departures,
    ROUND(AVG(scheduled_share), 4) AS avg_scheduled_share,
    ROUND(AVG(charter_share), 4) AS avg_charter_share,
    ROUND(AVG(congestion_proxy_score), 2) AS avg_congestion_proxy_score,
    ROUND(AVG(route_reliability_proxy_score), 2) AS reliability_proxy_score
FROM international_departures
GROUP BY airport_pair, us_gateway_airport, foreign_airport, carrier;


CREATE VIEW vw_airport_heatmap AS
SELECT
    us_gateway_airport,
    foreign_airport,
    airport_pair,
    year,
    month,
    SUM(total_departures) AS total_departures,
    ROUND(AVG(congestion_proxy_score), 2) AS congestion_proxy_score,
    ROUND(AVG(route_reliability_proxy_score), 2) AS reliability_proxy_score
FROM international_departures
GROUP BY
    us_gateway_airport,
    foreign_airport,
    airport_pair,
    year,
    month;


CREATE VIEW vw_what_if_scenarios AS
SELECT
    airport_pair,
    carrier,
    us_gateway_airport,
    foreign_airport,
    year,
    month,
    SUM(total_departures) AS total_departures,
    ROUND(AVG(congestion_proxy_score), 2) AS baseline_congestion_score,
    ROUND(AVG(route_reliability_proxy_score), 2) AS baseline_reliability_score,

    ROUND(
        GREATEST(
            AVG(route_reliability_proxy_score)
            - CASE
                WHEN AVG(congestion_proxy_score) >= 4 THEN 15
                WHEN AVG(congestion_proxy_score) >= 3 THEN 10
                ELSE 5
              END,
            0
        ),
        2
    ) AS storm_day_reliability_estimate,

    ROUND(
        GREATEST(
            AVG(route_reliability_proxy_score)
            - CASE
                WHEN MAX(is_peak_travel_month) = 1 THEN 12
                ELSE 7
              END,
            0
        ),
        2
    ) AS peak_day_reliability_estimate

FROM international_departures
GROUP BY
    airport_pair,
    carrier,
    us_gateway_airport,
    foreign_airport,
    year,
    month;