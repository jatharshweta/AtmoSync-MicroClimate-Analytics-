# AtmoSync – Micro-Climate Arbitrage Analytics

**An IoT Data Streaming and Analytics Prototype for Perishable Agricultural Transportation**

## About the Project

AtmoSync is a data analytics prototype designed to monitor simulated micro-climate conditions during the transportation of perishable agricultural products and explore agricultural market-price opportunities.

The project combines Python-based IoT sensor simulation, Apache Kafka event streaming, Snowflake cloud data warehousing, dbt-based data transformation, and dashboard visualization.

It demonstrates how sensor readings can be generated, streamed, stored, transformed, analyzed, and used to support container monitoring and exploratory market recommendations.

## Project Objectives

- Simulate sensor readings for multiple transportation containers.
- Monitor temperature, humidity, and vibration.
- Stream sensor events using Apache Kafka.
- Store sensor readings in Snowflake.
- Transform raw sensor data using dbt.
- Perform container-level analytics.
- Analyze historical container routes.
- Analyze temperature fluctuations.
- Explore agricultural commodity market prices.
- Develop container-wise spoilage risk analysis.
- Explore market recommendations based on analytical results.
- Build business intelligence dashboards.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | IoT sensor simulation and data processing |
| Apache Kafka 4.4.0 | Event streaming |
| Docker | Kafka container deployment |
| Snowflake | Cloud data warehouse |
| dbt Core | Data transformation and testing |
| SQL | Data querying and analytics |
| Streamlit | Prototype analytics dashboard |
| Apache Superset | Planned business intelligence platform |
| GitHub | Version control and documentation |

## System Architecture

### 1. Sensor Event Generation and Streaming

```text
Python IoT Simulator
        |
        v
Sensor Readings (CSV / JSON)
        |
        v
Kafka Producer
        |
        v
Kafka Topic
(sensor_readings)
        |
        v
Python Kafka Consumer
        |
        v
Snowflake
(Automatic Integration Pending)
```

### 2. Data Warehousing and Analytics

```text
Sensor Readings CSV
        |
        v
Manual CSV Upload
        |
        v
Snowflake RAW Table
        |
        v
dbt Staging Models
        |
        v
dbt Analytics Models
        |
        v
Snowflake ANALYTICS Schema
        |
        v
Streamlit Dashboard
        |
        v
Apache Superset
(Planned)
```

**Integration note:** Kafka Producer and Consumer components have been developed. The producer has successfully published sensor messages. Snowflake raw data has been loaded through manual CSV upload. Automatic Kafka-to-Snowflake ingestion is still pending final integration and verification.

## Implemented Features

### 1. Python IoT Sensor Simulation

- Generates synthetic sensor readings.
- Simulates two transportation containers.
- Generates temperature, humidity, and vibration values.
- Saves sensor readings in CSV format.
- Applies configurable prototype validation ranges.

### 2. Apache Kafka Integration

- Configured Kafka in KRaft mode using Docker.
- Created the `sensor_readings` topic.
- Implemented a Python Kafka Producer.
- Implemented a Python Kafka Consumer.
- Successfully published 20 JSON sensor messages during previous producer testing.
- Automatic Kafka-to-Snowflake integration requires final verification.

### 3. Snowflake Data Warehouse

Configured Snowflake database objects:

- Database: `ATMOSYNC_DB`
- Raw Schema: `RAW`
- Raw Table: `SENSOR_READINGS`
- Analytics Schema: `ANALYTICS`
- Stage: `ATMOSYNC_CSV_STAGE`

The project uses Snowflake to store sensor readings and transformed analytical data.

**Previously recorded database status:**

| Metric | Value |
|---|---:|
| Total sensor records | 40 |
| Container 1 records | 20 |
| Container 2 records | 20 |

### 4. dbt Data Transformation

Configured dbt Core with the Snowflake adapter.

Implemented analytical models include:

1. `stg_sensor_readings` – Cleans and classifies raw sensor readings.
2. `container_analytics` – Calculates container metrics and uses market-price information.
3. `spoilage_arbitrage` – Performs prototype risk classification and generates market recommendations.
4. `container_routes_analysis` – Analyzes historical container routes and travel duration.
5. `temperature_analysis` – Analyzes temperature readings and temperature status.

Additional seed datasets:

- `market_prices.csv`
- `container_routes.csv`

The project contains seven dbt models in total, including the default example models.

### 5. dbt Data Quality and Documentation

Implemented data quality tests for required columns and accepted values.

**Previously verified test results:**

| Metric | Result |
|---|---:|
| Models detected | 7 |
| Seeds detected | 2 |
| Data tests | 33 |
| Tests passed | 33 |
| Tests failed | 0 |

Additional verification:

- `dbt compile` completed successfully with exit code 0.
- `dbt docs generate` completed successfully.
- dbt documentation browser opened successfully.
- Project model structure and lineage graph were inspected.

### 6. Streamlit Analytics Dashboard

Developed an additional Streamlit-based dashboard prototype with the following sections:

- **Overview & Analytics:** Project analytics overview.
- **Container Monitoring:** Container-wise sensor monitoring.
- **Market Intelligence:** Displays analytical results retrieved from Snowflake.

The Market Intelligence section successfully retrieved two analytical records from Snowflake during testing.

The displayed prototype results included:

- Container IDs: `CONT_001` and `CONT_002`
- Commodity: Tomato
- Mock price: ₹50/kg
- Distance: 375 km
- Risk classification: LOW
- Recommendation: NORMAL – Continue monitoring

The current market recommendation is exploratory and based on mock data. It is not yet a complete net-profit optimization system.

**Note:** Streamlit is an additional prototype interface. It does not replace the original Apache Superset requirement.

### 7. Apache Superset – Planned Implementation

Apache Superset is the planned BI platform in the original project requirements.

Planned visualizations:

- Raw sensor readings table.
- Temperature fluctuation charts.
- Humidity monitoring.
- Vibration monitoring.
- Historical container route analysis.
- Container-wise analytics.
- Market-price comparison.
- Container risk monitoring.

**Status:** Deployment, Snowflake connection, user roles, and final dashboards are pending.

## Project Structure

```text
AtmoSync/
│
├── main.py
├── sensor_readings.csv
├── requirements.txt
├── PROJECT_STATUS.md
├── project_architecture.md
├── data_sources.md
│
├── kafka/
│   ├── producer.py
│   ├── consumer.py
│   └── consumer_backup_before_snowflake.py
│
├── frontend/
│   └── app.py
│
├── atmosync_dbt/
│   ├── dbt_project.yml
│   ├── seeds/
│   │   ├── market_prices.csv
│   │   └── container_routes.csv
│   │
│   └── models/
│       ├── stg_sensor_readings.sql
│       ├── container_analytics.sql
│       ├── spoilage_arbitrage.sql
│       ├── container_routes_analysis.sql
│       ├── temperature_analysis.sql
│       └── schema.yml
│
└── README.md
```

## Assumptions and Limitations

- Sensor readings are synthetic and generated for prototype testing.
- Configured sensor ranges are prototype assumptions, not verified agricultural transportation standards.
- `VALID` indicates compliance with configured prototype ranges only; it does not confirm food safety or absence of spoilage.
- Automatic Kafka-to-Snowflake integration is not yet verified.
- Current Snowflake raw data was loaded through manual CSV upload.
- Market prices are mock reference data and require validation against dated market sources.
- Risk classifications are rule-based prototype logic, not a validated spoilage prediction model.
- Current recommendations are exploratory and not production-ready decisions.
- Transport cost, demand, and complete net arbitrage margin calculations require further implementation.

## Future Scope

- Automate Kafka-to-Snowflake ingestion.
- Integrate verified agricultural market-price data.
- Develop spoilage degradation curves and time-to-spoilage calculations.
- Calculate transport costs and net arbitrage margins.
- Improve container-wise market recommendations.
- Deploy Apache Superset dashboards.
- Schedule automated dbt runs.
- Optimize Snowflake queries and storage.
- Implement Slack and Email alerts for at-risk containers.
- Perform complete end-to-end pipeline testing.

## Documentation

- [Project Architecture](project_architecture.md)
- [Data Sources and Dataset Documentation](data_sources.md)
- [Project Status](PROJECT_STATUS.md)

---

**Project:** AtmoSync – Micro-Climate Arbitrage Analytics  
**Developer:** Shweta Jathar  
**Repository:** [AtmoSync on GitHub](https://github.com/jatharshweta/AtmoSync-MicroClimate-Analytics-)

## Latest Implementation Status — 29 November 2026

### Completed
- Implemented dbt staging and analytics models.
- Added container alert and alert summary models.
- Added container rerouting recommendations.
- Configured automated dbt pipeline using Windows Scheduled Task.
- Successfully executed and verified the dbt build manually.
- Generated and served dbt documentation.
- Implemented Streamlit analytics dashboard connected to Snowflake.

### Latest dbt Validation
- Seeds: 2
- Table models: 11
- Data tests: 42
- Successful build results: 55
- Warnings: 0
- Errors: 0

### Pending / Future Improvements
- Apache Superset deployment.
- Automatic Kafka-to-Snowflake ingestion verification.
- Verification of scheduled 8 AM execution.
- Actual Slack and Email notifications.
- Snowflake performance benchmarking.

### Important Limitations
- Sensor readings and market prices use simulated data.
- Spoilage risk scores are prototype condition-breach indicators.
- Rerouting recommendations are based on calculated market margins.
- Alert models generate reports; external notifications are not implemented.

## Week 4 � Advanced Analytics and Automation

### Implemented Features
- Advanced Spoilage Risk Analysis
- Temperature, Humidity and Vibration Risk Factors
- Net Arbitrage Margin Calculation
- Kafka Consumer for Snowflake Data Ingestion
- dbt Pipeline Script

### Pending Tasks
- Apache Superset Dashboard
- Slack and Email Alerts
- Windows Task Scheduler Setup
- Final End-to-End Testing

### Project Data Note
Sensor readings, commodity prices and financial assumptions currently use prototype/mock data. Final validation is pending.

## Python Dependencies

| Package | Purpose |
|---|---|
| kafka-python | Kafka producer and consumer |
| snowflake-connector-python | Connect Python with Snowflake |
| dbt-snowflake | Data transformation using dbt |
| pandas | Data cleaning and analysis |

## Additional Project Tools
- Python
- Apache Kafka
- Snowflake
- dbt
- Streamlit
- Power BI
- Git and GitHub

## Documentation

- [Project Summary](PROJECT_SUMMARY.md)
- [Setup Guide](SETUP_GUIDE.md)
- [Week 4 Implementation](WEEK4_IMPLEMENTATION.md)
- [Changelog](CHANGELOG.md)
- [Documentation Index](DOCUMENTATION_INDEX.md)
- [Project Status](PROJECT_STATUS.md)
- [Project Architecture](project_architecture.md)
- [Data Sources](data_sources.md)
