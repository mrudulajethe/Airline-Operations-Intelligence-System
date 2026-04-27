-- ============================================================
-- Airline Operations Intelligence System
-- Analytical SQL Queries
-- Dataset: International Report Departures
-- ============================================================


-- 1. Row count and date coverage
SELECT
    COUNT(*) AS row_count,
    MIN(data_date) AS min_date,
    MAX(data_date) AS max_date
FROM international_departures;


-- 2. Monthly departure trend
SELECT
    year,
    month,
    month_name,
    SUM(total_departures) AS total_departures,
    SUM(scheduled_departures) AS scheduled_departures,
    SUM(charter_departures) AS charter_departures
FROM international_departures
GROUP BY year, month, month_name
ORDER BY year, month;


-- 3. Top U.S. gateway airports by departure volume
SELECT
    us_gateway_airport,
    SUM(total_departures) AS total_departures,
    SUM(scheduled_departures) AS scheduled_departures,
    SUM(charter_departures) AS charter_departures,
    ROUND(AVG(congestion_proxy_score), 2) AS avg_congestion_proxy_score
FROM international_departures
GROUP BY us_gateway_airport
ORDER BY total_departures DESC
LIMIT 20;


-- 4. Airport congestion ranking
SELECT
    us_gateway_airport,
    year,
    month,
    SUM(total_departures) AS monthly_departures,
    ROUND(AVG(congestion_proxy_score), 2) AS congestion_proxy_score,
    CASE
        WHEN SUM(total_departures) >= 10000 THEN 'Severe Congestion'
        WHEN SUM(total_departures) >= 5000 THEN 'High Congestion'
        WHEN SUM(total_departures) >= 2000 THEN 'Moderate Congestion'
        ELSE 'Low Congestion'
    END AS congestion_level
FROM international_departures
GROUP BY us_gateway_airport, year, month
ORDER BY monthly_departures DESC
LIMIT 50;


-- 5. Carrier performance trends
SELECT
    carrier,
    year,
    month,
    SUM(total_departures) AS total_departures,
    SUM(scheduled_departures) AS scheduled_departures,
    SUM(charter_departures) AS charter_departures,
    ROUND(AVG(scheduled_share), 4) AS avg_scheduled_share,
    ROUND(AVG(charter_share), 4) AS avg_charter_share,
    ROUND(AVG(route_reliability_proxy_score), 2) AS avg_route_reliability_proxy_score
FROM international_departures
GROUP BY carrier, year, month
ORDER BY year, month, total_departures DESC;


-- 6. Top carriers by total international departures
SELECT
    carrier,
    SUM(total_departures) AS total_departures,
    SUM(scheduled_departures) AS scheduled_departures,
    SUM(charter_departures) AS charter_departures,
    ROUND(AVG(scheduled_share), 4) AS avg_scheduled_share,
    ROUND(AVG(charter_share), 4) AS avg_charter_share,
    ROUND(AVG(route_reliability_proxy_score), 2) AS avg_reliability_proxy_score
FROM international_departures
GROUP BY carrier
ORDER BY total_departures DESC
LIMIT 20;


-- 7. Route reliability ranking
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
GROUP BY airport_pair, us_gateway_airport, foreign_airport, carrier
HAVING SUM(total_departures) >= 100
ORDER BY reliability_proxy_score DESC, total_departures DESC
LIMIT 50;


-- 8. Least reliable high-volume routes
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
GROUP BY airport_pair, us_gateway_airport, foreign_airport, carrier
HAVING SUM(total_departures) >= 100
ORDER BY reliability_proxy_score ASC, total_departures DESC
LIMIT 50;


-- 9. Peak travel month analysis
SELECT
    year,
    month,
    month_name,
    is_peak_travel_month,
    SUM(total_departures) AS total_departures,
    COUNT(DISTINCT us_gateway_airport) AS active_us_airports,
    COUNT(DISTINCT foreign_airport) AS active_foreign_airports,
    COUNT(DISTINCT carrier) AS active_carriers,
    COUNT(DISTINCT airport_pair) AS active_routes
FROM international_departures
GROUP BY year, month, month_name, is_peak_travel_month
ORDER BY total_departures DESC;


-- 10. Airport-pair volume analysis
SELECT
    airport_pair,
    us_gateway_airport,
    foreign_airport,
    SUM(total_departures) AS total_departures,
    COUNT(DISTINCT carrier) AS number_of_carriers,
    COUNT(DISTINCT year) AS years_active,
    COUNT(DISTINCT month) AS months_active,
    ROUND(AVG(congestion_proxy_score), 2) AS avg_congestion_proxy_score,
    ROUND(AVG(route_reliability_proxy_score), 2) AS avg_reliability_proxy_score
FROM international_departures
GROUP BY airport_pair, us_gateway_airport, foreign_airport
ORDER BY total_departures DESC
LIMIT 50;


-- 11. Airport heatmap-ready table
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
    month
ORDER BY total_departures DESC;


-- 12. What-if scenario baseline table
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
        AVG(route_reliability_proxy_score)
        - CASE
            WHEN AVG(congestion_proxy_score) >= 4 THEN 15
            WHEN AVG(congestion_proxy_score) >= 3 THEN 10
            ELSE 5
          END,
        2
    ) AS storm_day_reliability_estimate,
    ROUND(
        AVG(route_reliability_proxy_score)
        - CASE
            WHEN MAX(is_peak_travel_month) = 1 THEN 12
            ELSE 7
          END,
        2
    ) AS peak_day_reliability_estimate
FROM international_departures
GROUP BY
    airport_pair,
    carrier,
    us_gateway_airport,
    foreign_airport,
    year,
    month
HAVING SUM(total_departures) >= 50
ORDER BY total_departures DESC;