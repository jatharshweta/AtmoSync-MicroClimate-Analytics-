{{ config(materialized='table') }}

SELECT
    alert_status,
    alert_priority,
    COUNT(DISTINCT container_id) AS total_containers,
    CURRENT_TIMESTAMP() AS summary_generated_at

FROM {{ ref('container_alerts') }}

GROUP BY
    alert_status,
    alert_priority