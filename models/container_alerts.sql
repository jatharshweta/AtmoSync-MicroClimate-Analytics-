{{ config(materialized='table') }}

SELECT
    container_id,
    risk_level,
    advanced_spoilage_risk_score,
    out_of_range_exposure_minutes,
    recommendation,

    CASE
        WHEN risk_level IN ('CRITICAL', 'HIGH') THEN 'CRITICAL ALERT'
        WHEN risk_level = 'MEDIUM' THEN 'WARNING'
        WHEN risk_level = 'INSUFFICIENT DATA' THEN 'DATA ALERT'
        ELSE 'NORMAL'
    END AS alert_status,

    CASE
        WHEN risk_level IN ('CRITICAL', 'HIGH') THEN 'P1'
        WHEN risk_level = 'MEDIUM' THEN 'P2'
        WHEN risk_level = 'INSUFFICIENT DATA' THEN 'INFO'
        ELSE 'P3'
    END AS alert_priority,

    CASE
        WHEN risk_level IN ('CRITICAL', 'HIGH')
            THEN 'Immediate container inspection required'
        WHEN risk_level = 'MEDIUM'
            THEN 'Monitor container conditions closely'
        WHEN risk_level = 'INSUFFICIENT DATA'
            THEN 'Collect more sensor readings'
        ELSE 'Continue routine monitoring'
    END AS alert_message,

    CURRENT_TIMESTAMP() AS alert_generated_at

FROM {{ ref('spoilage_arbitrage') }}
