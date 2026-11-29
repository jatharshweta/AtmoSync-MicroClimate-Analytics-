{{ config(materialized='table') }}

WITH assumptions AS (
    SELECT
        20.00 AS purchase_cost_per_kg,
        0.05 AS transport_cost_per_kg_km,
        100.00 AS cargo_weight_kg
),
container_status AS (
    SELECT
        container_id,
        avg_temperature,
        avg_humidity,
        risk_level
    FROM {{ ref('spoilage_arbitrage') }}
),
market_options AS (
    SELECT
        c.container_id,
        c.avg_temperature,
        c.avg_humidity,
        c.risk_level,
        m.market_name,
        m.commodity,
        m.price_per_kg,
        m.distance_km,
        a.purchase_cost_per_kg,
        a.transport_cost_per_kg_km,
        a.cargo_weight_kg
    FROM container_status c
    CROSS JOIN {{ ref('market_prices') }} m
    CROSS JOIN assumptions a
),
financial_analysis AS (
    SELECT *,
        ROUND(price_per_kg * cargo_weight_kg, 2) AS expected_revenue,
        ROUND(distance_km * transport_cost_per_kg_km * cargo_weight_kg, 2)
            AS estimated_transport_cost,
        ROUND(purchase_cost_per_kg * cargo_weight_kg, 2)
            AS estimated_purchase_cost
    FROM market_options
),
margin_analysis AS (
    SELECT *,
        ROUND(
            expected_revenue - estimated_transport_cost - estimated_purchase_cost,
            2
        ) AS estimated_net_margin
    FROM financial_analysis
),
ranked_markets AS (
    SELECT *,
        ROW_NUMBER() OVER (
            PARTITION BY container_id, commodity
            ORDER BY estimated_net_margin DESC
        ) AS market_rank
    FROM margin_analysis
)
SELECT
    container_id,
    avg_temperature,
    avg_humidity,
    risk_level,
    market_name,
    commodity,
    price_per_kg,
    distance_km,
    cargo_weight_kg,
    expected_revenue,
    estimated_purchase_cost,
    estimated_transport_cost,
    estimated_net_margin,
    market_rank,
    CASE
        WHEN risk_level = 'HIGH'
            THEN 'URGENT - Review container before dispatch'
        WHEN risk_level = 'MEDIUM'
            THEN 'MONITOR - Evaluate dispatch conditions'
        WHEN market_rank = 1
            THEN 'RECOMMENDED - Highest estimated net margin'
        ELSE 'ALTERNATIVE MARKET'
    END AS market_recommendation
FROM ranked_markets
