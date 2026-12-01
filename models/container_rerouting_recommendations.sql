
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
        market_recommendation
    FROM {{ ref('market_arbitrage_analysis') }}
),

best_market AS (
    SELECT *
    FROM ranked_options
    WHERE market_rank = 1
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

       CASE
        WHEN risk_level = 'CRITICAL'
            THEN 'CRITICAL - HOLD DISPATCH AND INSPECT IMMEDIATELY'

        WHEN risk_level = 'INSUFFICIENT DATA'
            THEN 'DATA INSUFFICIENT - VERIFY SENSOR DATA BEFORE DISPATCH'

        WHEN risk_level = 'HIGH'
            THEN 'URGENT INSPECTION - Review before dispatch'

        WHEN risk_level = 'MEDIUM'
            THEN 'CAUTION - Verify container conditions before dispatch'

        ELSE 'ROUTE REVIEW - Consider the highest-margin market'
    END AS rerouting_action,

    CURRENT_TIMESTAMP() AS recommendation_generated_at

FROM best_market
