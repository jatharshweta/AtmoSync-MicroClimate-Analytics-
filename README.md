\# AtmoSync – Micro-Climate Arbitrage Analytics



\## Project Overview

AtmoSync is a prototype data analytics project that monitors simulated IoT sensor readings and analyzes container conditions, market prices, and potential arbitrage opportunities.



\## Objectives

\- Monitor temperature, humidity, and vibration.

\- Stream simulated sensor data using Apache Kafka.

\- Store sensor readings in Snowflake.

\- Clean and transform data using dbt.

\- Analyze container conditions and market profitability.

\- Generate container alerts and rerouting recommendations.



\## Technology Stack

\- Python – IoT data simulation

\- Apache Kafka – Data streaming

\- Snowflake – Data warehouse

\- dbt Core – Data transformation and testing

\- Streamlit – Interim analytics dashboard

\- SQL – Data analysis



\## Project Workflow

1\. Generate simulated IoT sensor readings.

2\. Send readings through Kafka.

3\. Store the readings in Snowflake.

4\. Transform and analyze data using dbt.

5\. Calculate market margins and container risk indicators.

6\. Generate alert reports and rerouting recommendations.

7\. Display analytics through the Streamlit dashboard.



\## Key Features

\- Temperature, humidity, and vibration monitoring.

\- Kafka-based sensor data streaming.

\- Snowflake data storage.

\- dbt staging and transformation models.

\- Container condition and risk analysis.

\- Market arbitrage margin calculation.

\- Container alert reports.

\- Market-based rerouting recommendations.



\## dbt Validation

The dbt build completed successfully with:

\- 2 seeds

\- 10 table models

\- 33 data tests



\## Project Documentation

dbt documentation can be generated using:



```bash

dbt docs generate

dbt docs serve --port 8081

```



Open `http://localhost:8081` to view the documentation.



\## Important Notes

\- Sensor readings and market prices are simulated/mock data.

\- Risk scores are prototype condition-breach indicators, not scientifically validated spoilage predictions.

\- Rerouting recommendations are based on calculated market margins, not real-time route optimization.

\- Streamlit is currently used as an interim dashboard. Apache Superset integration is pending.

\- Automated external Slack/email notifications and actual Snowflake performance optimization are not yet implemented.



\## Project Status

Core data simulation, Kafka streaming, Snowflake storage, dbt transformations, and dbt validation have been completed. Dashboard integration and remaining advanced features are ongoing.
