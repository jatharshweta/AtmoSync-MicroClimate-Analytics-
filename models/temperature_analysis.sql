
{{ config(materialized='table') }}

SELECT
    container_id,
    reading_timestamp,
    temperature_c,

    ROUND(
        AVG(temperature_c) OVER (
            PARTITION BY container_id
            ORDER BY reading_timestamp
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ), 2
    ) AS rolling_avg_temperature,

    CASE
        WHEN temperature_c > 8 THEN 'HIGH'
        WHEN temperature_c < 2 THEN 'LOW'
        ELSE 'NORMAL'
    END AS temperature_status

FROM {{ ref('stg_sensor_readings') }}
