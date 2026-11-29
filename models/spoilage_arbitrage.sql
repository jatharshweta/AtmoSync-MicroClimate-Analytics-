{{ config(materialized='table') }}

WITH sensor_readings AS (
    SELECT
        container_id,
        reading_timestamp,
        prototype_condition,
        LEAD(reading_timestamp) OVER (
            PARTITION BY container_id
            ORDER BY reading_timestamp
        ) AS next_timestamp
    FROM {{ ref('stg_sensor_readings') }}
),
exposure_intervals AS (
    SELECT
        container_id,
        CASE
            WHEN DATEDIFF('second', reading_timestamp, next_timestamp)
                 BETWEEN 1 AND 600
            THEN DATEDIFF('second', reading_timestamp, next_timestamp)
            ELSE 0
        END AS observed_seconds,
        CASE
            WHEN prototype_condition = 'CHECK_REQUIRED'
             AND DATEDIFF('second', reading_timestamp, next_timestamp)
                 BETWEEN 1 AND 600
            THEN DATEDIFF('second', reading_timestamp, next_timestamp)
            ELSE 0
        END AS breach_seconds
    FROM sensor_readings
),
exposure_summary AS (
    SELECT
        container_id,
        SUM(observed_seconds) AS observed_seconds,
        SUM(breach_seconds) AS breach_seconds
    FROM exposure_intervals
    GROUP BY container_id
),
container_metrics AS (
    SELECT
        container_id,
        observed_seconds,
        ROUND(observed_seconds / 60.0, 2) AS observed_monitoring_minutes,
        ROUND(breach_seconds / 60.0, 2) AS out_of_range_exposure_minutes,
        ROUND(100.0 * breach_seconds / NULLIF(observed_seconds, 0), 2)
            AS condition_breach_percent
    FROM exposure_summary
),
container_risk AS (
    SELECT
        c.*,
        m.observed_monitoring_minutes,
        m.out_of_range_exposure_minutes,
        COALESCE(m.condition_breach_percent, 0) AS degradation_risk_score,
        CASE
            WHEN m.observed_seconds IS NULL OR m.observed_seconds = 0
                THEN 'INSUFFICIENT DATA'
            WHEN m.condition_breach_percent >= 50 THEN 'HIGH'
            WHEN m.condition_breach_percent >= 20 THEN 'MEDIUM'
            ELSE 'LOW'
        END AS risk_level
    FROM {{ ref('container_analytics') }} c
    LEFT JOIN container_metrics m
        ON c.container_id = m.container_id
)
SELECT
    container_id,
    total_readings,
    avg_temperature,
    avg_humidity,
    avg_vibration,
    check_required_count,
    observed_monitoring_minutes,
    out_of_range_exposure_minutes,
    degradation_risk_score,
    risk_level,
    market_name AS recommended_market,
    commodity,
    price_per_kg,
    distance_km,
    CASE
        WHEN risk_level = 'HIGH'
            THEN 'URGENT REVIEW - Inspect container and evaluate rerouting'
        WHEN risk_level = 'MEDIUM'
            THEN 'MONITOR - Check container conditions frequently'
        WHEN risk_level = 'INSUFFICIENT DATA'
            THEN 'DATA CHECK - Insufficient monitoring history'
        ELSE 'NORMAL - Continue monitoring'
    END AS recommendation
FROM container_risk
