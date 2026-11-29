
{{ config(materialized='table') }}

SELECT
    container_id,
    origin,
    destination,
    TO_TIMESTAMP_NTZ(departure_timestamp) AS departure_timestamp,
    TO_TIMESTAMP_NTZ(arrival_timestamp) AS arrival_timestamp,
    distance_km,
    DATEDIFF(
        'minute',
        TO_TIMESTAMP_NTZ(departure_timestamp),
        TO_TIMESTAMP_NTZ(arrival_timestamp)
    ) AS travel_duration_minutes
FROM {{ ref('container_routes') }}
