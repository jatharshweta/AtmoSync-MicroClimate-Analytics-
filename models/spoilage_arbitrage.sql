
{{ config(materialized='table') }}

WITH sensor_readings AS (
    SELECT
        container_id,
        reading_timestamp,
        temperature_c,
        humidity_percent,
        vibration_mm_s,
        prototype_condition,
        LEAD(reading_timestamp) OVER (
            PARTITION BY container_id
            ORDER BY reading_timestamp
        ) AS next_timestamp
    FROM {{ ref('stg_sensor_readings') }}
),

exposure_intervals AS (
    SELECT
        *,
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

container_metrics AS (
    SELECT
        container_id,
        SUM(observed_seconds) AS observed_seconds,
        SUM(breach_seconds) AS breach_seconds,
        AVG(temperature_c) AS avg_temperature,
        AVG(humidity_percent) AS avg_humidity,
        AVG(vibration_mm_s) AS avg_vibration
    FROM exposure_intervals
    GROUP BY container_id
),

risk_scores AS (
    SELECT
        *,

        ROUND(
            LEAST(100, GREATEST(0,
                CASE
                    WHEN avg_temperature BETWEEN 2 AND 8 THEN 0
                    WHEN avg_temperature < 2 THEN (2 - avg_temperature) * 10
                    ELSE (avg_temperature - 8) * 10
                END
            )), 2
        ) AS temperature_risk_score,

        ROUND(
            LEAST(100, GREATEST(0,
                CASE
                    WHEN avg_humidity BETWEEN 80 AND 95 THEN 0
                    WHEN avg_humidity < 80 THEN (80 - avg_humidity) * 2
                    ELSE (avg_humidity - 95) * 2
                END
            )), 2
        ) AS humidity_risk_score,

        ROUND(
            LEAST(100, GREATEST(0, COALESCE(avg_vibration, 0) * 20)),
            2
        ) AS vibration_risk_score,

        ROUND(
            100.0 * breach_seconds / NULLIF(observed_seconds, 0),
            2
        ) AS exposure_risk_score

    FROM container_metrics
),

advanced_risk AS (
    SELECT
        *,
        ROUND(
            0.30 * temperature_risk_score
            + 0.20 * humidity_risk_score
            + 0.10 * vibration_risk_score
            + 0.40 * COALESCE(exposure_risk_score, 0),
            2
        ) AS advanced_spoilage_risk_score
    FROM risk_scores
)

SELECT
    c.container_id,
    c.total_readings,
    c.avg_temperature,
    c.avg_humidity,
    c.avg_vibration,
    c.check_required_count,

    ROUND(a.observed_seconds / 60.0, 2)
        AS observed_monitoring_minutes,

    ROUND(a.breach_seconds / 60.0, 2)
        AS out_of_range_exposure_minutes,

    a.temperature_risk_score,
    a.humidity_risk_score,
    a.vibration_risk_score,
    a.exposure_risk_score,
    a.advanced_spoilage_risk_score,

    CASE
        WHEN a.observed_seconds IS NULL OR a.observed_seconds = 0
            THEN 'INSUFFICIENT DATA'
        WHEN a.advanced_spoilage_risk_score >= 75 THEN 'CRITICAL'
        WHEN a.advanced_spoilage_risk_score >= 50 THEN 'HIGH'
        WHEN a.advanced_spoilage_risk_score >= 25 THEN 'MEDIUM'
        ELSE 'LOW'
    END AS risk_level,

    c.market_name AS recommended_market,
    c.commodity,
    c.price_per_kg,
    c.distance_km,

    CASE
        WHEN a.observed_seconds IS NULL OR a.observed_seconds = 0
            THEN 'DATA CHECK - Insufficient monitoring history'
        WHEN a.advanced_spoilage_risk_score >= 75
            THEN 'CRITICAL - Immediate inspection and rerouting evaluation'
        WHEN a.advanced_spoilage_risk_score >= 50
            THEN 'HIGH - Urgent container inspection required'
        WHEN a.advanced_spoilage_risk_score >= 25
            THEN 'MEDIUM - Increase monitoring frequency'
        ELSE 'LOW - Continue normal monitoring'
    END AS recommendation

FROM {{ ref('container_analytics') }} c
LEFT JOIN advanced_risk a
    ON c.container_id = a.container_id
