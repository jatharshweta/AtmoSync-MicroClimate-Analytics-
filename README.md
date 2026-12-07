# AtmoSync – Micro-Climate Arbitrage Analytics

**An IoT Data Streaming and Analytics Prototype for Perishable Agricultural Transportation**

## About the Project

AtmoSync is a data analytics prototype designed to monitor simulated micro-climate conditions during the transportation of perishable agricultural products.

It combines Python-based sensor simulation, Apache Kafka, Snowflake, dbt, SQL analytics and Streamlit visualization.

The system analyzes sensor readings and market reference data to support container monitoring, spoilage-risk assessment and market recommendations.

## Project Objectives

- Simulate sensor readings for transportation containers.
- Monitor temperature, humidity and vibration.
- Stream sensor events using Apache Kafka.
- Store sensor data in Snowflake.
- Transform raw data using dbt.
- Perform container-level analytics.
- Analyze temperature conditions and transportation routes.
- Calculate spoilage risk and arbitrage margins.
- Generate alerts and rerouting recommendations.
- Display analytical results through an interactive dashboard.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Sensor simulation and data processing |
| Apache Kafka | Real-time event streaming |
| Docker | Kafka deployment |
| Snowflake | Cloud data warehouse |
| dbt Core | Data transformation and testing |
| SQL | Analytical queries |
| Streamlit | Interactive dashboard |
| Plotly | Data visualization |
| Pandas | Data processing |
| Git and GitHub | Version control |

## System Architecture

### 1. Sensor Data Generation and Streaming

```text
Python IoT Simulator
        |
        v
Sensor Readings CSV
        |
        v
Kafka Producer
        |
        v
Kafka Topic
(sensor_readings)
        |
        v
Kafka Consumer
        |
        v
Snowflake RAW Table
```

Producer and consumer implementations are available. Complete Kafka-to-Snowflake integration requires final verification.

### 2. Data Transformation and Analytics

```text
Snowflake RAW
      |
      v
dbt Staging Models
      |
      v
dbt Analytics Models
      |
      v
Snowflake Analytics Tables
      |
      v
Streamlit Dashboard
```

CSV-based data loading is also supported for the existing Snowflake RAW data.

## Implemented Features

### 1. Python Sensor Simulation

- Generates synthetic sensor readings.
- Simulates two transportation containers.
- Generates temperature, humidity and vibration values.
- Stores readings in CSV format.
- Continuously appends sensor readings.

### 2. Apache Kafka

- Kafka topic: `sensor_readings`
- Python Kafka Producer.
- Python Kafka Consumer.
- Producer monitors newly appended CSV records.
- Consumer is configured for Snowflake ingestion.
- Manual Kafka offset commits and Snowflake MERGE operations are implemented.

### 3. Snowflake Data Warehouse

Configured database objects:

- Database: `ATMOSYNC_DB`
- Raw Schema: `RAW`
- Raw Table: `SENSOR_READINGS`
- Analytics Schema: `ANALYTICS`
- Stage: `ATMOSYNC_CSV_STAGE`

### 4. dbt Data Transformation

Implemented models include:

- `stg_sensor_readings` – Cleans and classifies sensor readings.
- `container_analytics` – Calculates container-level metrics.
- `spoilage_arbitrage` – Calculates spoilage-risk scores.
- `market_arbitrage_analysis` – Performs financial and market analysis.
- `container_rerouting_recommendations` – Generates market recommendations.
- `container_routes_analysis` – Analyzes transportation routes.
- `temperature_analysis` – Analyzes temperature readings.
- `container_alerts` – Generates container alerts.
- `alert_summary` – Summarizes alert information.

Seed datasets:

- `market_prices.csv`
- `container_routes.csv`

### 5. Advanced Analytics

- Temperature risk scoring.
- Humidity risk scoring.
- Vibration risk scoring.
- Out-of-range exposure analysis.
- Combined spoilage-risk classification.
- Estimated purchase cost.
- Estimated transportation cost.
- Estimated spoilage loss.
- Net arbitrage margin calculation.
- Market ranking and profitability analysis.
- Container rerouting recommendations.

### 6. Streamlit Dashboard

The dashboard contains three main sections:

- **Overview & Analytics:** Project-level analytical overview.
- **Container Monitoring:** Container-wise sensor monitoring and alerts.
- **Market Intelligence:** Market prices, profitability and recommendations.

Additional features:

- Interactive Plotly charts.
- Container-level analytics.
- Sensor alert summaries.
- Market filters.
- Data quality summary cards.

### 7. Data Validation

The validation script checks:

- Required CSV columns.
- Missing values.
- Invalid numeric values.
- Duplicate records.
- Sensor range errors