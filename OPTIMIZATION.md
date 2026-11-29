# AtmoSync – Snowflake Optimization

## 1. Current Data
AtmoSync stores IoT sensor readings in Snowflake.
The dbt models process temperature, humidity and vibration data.

## 2. Query Optimization
- Used dbt staging models to clean sensor data.
- Used SQL aggregation to calculate container metrics.
- Used window functions for time-based analysis.
- Used materialized tables for frequently accessed analytics.

## 3. Clustering Evaluation
Clustering can improve query performance on large sensor datasets.

Suggested clustering key:
CONTAINER_ID, READING_TIMESTAMP

Since the current prototype dataset is small, additional clustering
may not provide measurable performance benefits.

## 4. Materialized Views
Materialized views can help accelerate repeated analytical queries.
Their storage and maintenance costs should be evaluated before use.

## 5. Conclusion
Snowflake optimization techniques were evaluated for AtmoSync.
Future optimization can be performed as the IoT dataset grows.