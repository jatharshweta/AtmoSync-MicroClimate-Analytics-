{{ config(materialized='table') }}

WITH container_summary AS (
    SELECT
        container_id,
        COUNT(*) AS total_readings,
        ROUND(AVG(temperature_c), 2) AS avg_temperature,
        ROUND(AVG(humidity_percent), 2) AS avg_humidity,
        ROUND(AVG(vibration_mm_s), 2) AS avg_vibration,
        SUM(
            CASE
                WHEN prototype_condition = 'CHECK_REQUIRED'
                THEN 1
                ELSE 0
            END
        ) AS check_required_count
    FROM {{ ref('stg_sensor_readings') }}
    GROUP BY container_id
),

best_market AS (
    SELECT
        market_name,
        commodity,
        price_per_kg,
        distance_km
    FROM {{ ref('market_prices') }}
    QUALIFY ROW_NUMBER() OVER (
        ORDER BY price_per_kg DESC, distance_km ASC
    ) = 1
)

SELECT
    c.container_id,
    c.total_readings,
    c.avg_temperature,
    c.avg_humidity,
    c.avg_vibration,
    c.check_required_count,
    m.market_name,
    m.commodity,
    m.price_per_kg,
    m.distance_km
FROM container_summary c
CROSS JOIN best_market m