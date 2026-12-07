
{{ config(materialized='table') }}

WITH ranked_options AS (
    SELECT
        container_id,
        risk_level,
        market_name,
        commodity,
        price_per_kg,
        distance_km,
        estimated_transport_cost,
        estimated_net_margin,
        market_rank,
        market_recommendation,
        profitability_status,

        ROW_NUMBER() OVER (
            PARTITION BY container_id, commodity
            ORDER BY
                estimated_net_margin DESC,
                market_rank ASC
        ) AS recommendation_rank

    FROM {{ ref('market_arbitrage_analysis') }}
),

best_market AS (
    SELECT *
    FROM ranked_options
    WHERE recommendation_rank = 1
)

SELECT
    container_id,
    risk_level,
    market_name AS recommended_market,
    commodity,
    price_per_kg,
    distance_km,
    estimated_transport_cost,
    estimated_net_margin,
    profitability_status,

    CASE
        WHEN risk_level = 'CRITICAL'
            THEN 'CRITICAL - HOLD DISPATCH AND INSPECT IMMEDIATELY'

        WHEN risk_level = 'INSUFFICIENT DATA'
            THEN 'DATA INSUFFICIENT - VERIFY SENSOR DATA BEFORE DISPATCH'

        WHEN risk_level = 'HIGH'
            THEN 'URGENT INSPECTION - Review before dispatch'

        WHEN risk_level = 'MEDIUM'
            THEN 'CAUTION - Verify container conditions before dispatch'

        WHEN estimated_net_margin <= 0
            THEN 'NOT RECOMMENDED - Negative net margin'

        ELSE 'ROUTE REVIEW - Consider the highest-margin market'
    END AS rerouting_action,

    CASE
        WHEN risk_level IN ('CRITICAL', 'INSUFFICIENT DATA')
            THEN 'DISPATCH BLOCKED'
        WHEN estimated_net_margin <= 0
            THEN 'UNPROFITABLE'
        ELSE 'REVIEW REQUIRED'
    END AS dispatch_status,

    CURRENT_TIMESTAMP() AS recommendation_generated_at

FROM best_market
