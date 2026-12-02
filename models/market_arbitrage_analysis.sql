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
        risk_level,
        advanced_spoilage_risk_score
    FROM {{ ref('spoilage_arbitrage') }}
),

market_options AS (
    SELECT
        c.container_id,
        c.avg_temperature,
        c.avg_humidity,
        c.risk_level,
        c.advanced_spoilage_risk_score,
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
        ROUND(price_per_kg * cargo_weight_kg, 2)
            AS expected_revenue,

        ROUND(
            distance_km * transport_cost_per_kg_km * cargo_weight_kg,
            2
        ) AS estimated_transport_cost,

        ROUND(purchase_cost_per_kg * cargo_weight_kg, 2)
            AS estimated_purchase_cost,

        CASE
            WHEN risk_level = 'CRITICAL' THEN 0.30
            WHEN risk_level = 'HIGH' THEN 0.20
            WHEN risk_level = 'MEDIUM' THEN 0.10
            ELSE 0.00
        END AS spoilage_loss_rate

    FROM market_options
),

loss_analysis AS (
    SELECT *,
        ROUND(
            expected_revenue * spoilage_loss_rate,
            2
        ) AS estimated_spoilage_loss
    FROM financial_analysis
),

margin_analysis AS (
    SELECT *,
        ROUND(
            estimated_purchase_cost
            + estimated_transport_cost
            + estimated_spoilage_loss,
            2
        ) AS total_operational_cost,

        ROUND(
            expected_revenue
            - estimated_purchase_cost
            - estimated_transport_cost
            - estimated_spoilage_loss,
            2
        ) AS net_arbitrage_margin
    FROM loss_analysis
),

ranked_markets AS (
    SELECT *,
        ROW_NUMBER() OVER (
            PARTITION BY container_id, commodity
            ORDER BY net_arbitrage_margin DESC
        ) AS market_rank
    FROM margin_analysis
)

SELECT
    container_id,
    avg_temperature,
    avg_humidity,
    risk_level,
    advanced_spoilage_risk_score,
    market_name,
    commodity,
    price_per_kg,
    distance_km,
    cargo_weight_kg,
    expected_revenue,
    estimated_purchase_cost,
    estimated_transport_cost,
    spoilage_loss_rate,
    estimated_spoilage_loss,
    total_operational_cost,
    net_arbitrage_margin,
    net_arbitrage_margin AS estimated_net_margin,
    market_rank,

    ROUND(
        100.0 * net_arbitrage_margin
        / NULLIF(expected_revenue, 0),
        2
    ) AS net_margin_percentage,

    CASE
        WHEN risk_level IN ('CRITICAL', 'INSUFFICIENT DATA')
            THEN 'REVIEW REQUIRED'
        WHEN net_arbitrage_margin > 0
            THEN 'PROFITABLE'
        ELSE 'NOT PROFITABLE'
    END AS profitability_status,

    CASE
        WHEN risk_level IN ('CRITICAL', 'INSUFFICIENT DATA')
            THEN 'URGENT - Review container before dispatch'
        WHEN net_arbitrage_margin <= 0
            THEN 'NOT RECOMMENDED - Negative net margin'
        WHEN market_rank = 1
            THEN 'RECOMMENDED - Highest estimated net margin'
        ELSE 'ALTERNATIVE MARKET'
    END AS market_recommendation

FROM ranked_markets
