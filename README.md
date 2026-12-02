# AtmoSync - Micro-Climate Arbitrage Analytics

**An IoT Data Streaming and Analytics Prototype for Perishable Agricultural Transportation**

## About the Project

AtmoSync is a data analytics prototype designed to monitor simulated micro-climate conditions during the transportation of perishable agricultural products.

The project combines Python-based sensor simulation, Apache Kafka, Snowflake, dbt, SQL analytics and Streamlit visualization.

It explores how sensor readings and market reference data can support container monitoring, spoilage-risk analysis and agricultural market recommendations.

## Project Objectives

- Simulate sensor readings for transportation containers.
- Monitor temperature, humidity and vibration.
- Stream sensor events using Apache Kafka.
- Store sensor data in Snowflake.
- Transform raw data using dbt.
- Perform container-level analytics.
- Analyze temperature conditions and container routes.
- Calculate prototype spoilage risk and arbitrage margins.
- Generate container monitoring and rerouting recommendations.
- Display analytical results through a dashboard.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Sensor simulation and data processing |
| Apache Kafka | Event streaming |
| Docker | Kafka deployment |
| Snowflake | Cloud data warehouse |
| dbt Core | Data transformation and testing |
| SQL | Data analysis |
| Streamlit | Analytics dashboard |
| Plotly | Interactive visualizations |
| Git and GitHub | Version control |

## System Architecture

### 1. Sensor Data Generation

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

**Integration status:** Producer and Consumer code are implemented. Complete Kafka-to-Snowflake ingestion is pending final integration verification.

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
Snowflake ANALYTICS
      |
      v
Streamlit Dashboard
```

The existing Snowflake RAW data has also been loaded through CSV upload.

## Implemented Features

### 1. Python Sensor Simulation

- Generates synthetic sensor readings.
- Simulates two transportation containers.
- Generates temperature, humidity and vibration values.
- Stores readings in CSV format.

### 2. Apache Kafka

- Kafka topic: `sensor_readings`
- Python Kafka Producer implemented.
- Python Kafka Consumer implemented.
- Producer monitors newly appended CSV readings.
- Consumer is configured to save messages to Snowflake.
- End-to-end integration still requires final verification.

### 3. Snowflake Data Warehouse

Configured database objects:

- Database: `ATMOSYNC_DB`
- Raw Schema: `RAW`
- Raw Table: `SENSOR_READINGS`
- Analytics Schema: `ANALYTICS`
- Stage: `ATMOSYNC_CSV_STAGE`

### 4. dbt Data Transformation

Implemented project models include:

- `stg_sensor_readings` - Cleans and classifies sensor readings.
- `container_analytics` - Calculates container-level metrics.
- `spoilage_arbitrage` - Performs prototype spoilage-risk and arbitrage analysis.
- `container_routes_analysis` - Analyzes container route information.
- `temperature_analysis` - Analyzes temperature readings.
- Additional alert and analytics models.

Seed datasets include:

- `market_prices.csv`
- `container_routes.csv`

### 5. Advanced Analytics

- Temperature risk scoring.
- Humidity risk scoring.
- Vibration risk scoring.
- Exposure risk scoring.
- Combined spoilage-risk classification.
- Estimated purchase and transportation costs.
- Estimated spoilage loss.
- Net arbitrage margin calculation.
- Container rerouting recommendations.

### 6. Streamlit Dashboard

The dashboard contains three main sections:

- **Overview & Analytics:** Project-level analytical overview.
- **Container Monitoring:** Container-wise sensor monitoring and alerts.
- **Market Intelligence:** Market reference data and analytical recommendations.

Additional dashboard features include:

- Interactive Plotly charts.
- Sensor-wise alert summary.
- Container recommendations.
- Data quality summary cards.

### 7. Data Validation

The sensor validation script checks:

- Required CSV columns.
- Missing values.
- Invalid numeric values.
- Duplicate records.
- Sensor range errors.

Script: `scripts/validate_sensor_data.py`

### 8. Pipeline Automation

PowerShell pipeline script: `run_atmosync.ps1`

The script is configured to:

- Validate sensor data before dbt execution.
- Run `dbt build` after successful validation.
- Generate timestamp-based log files.
- Handle pipeline errors.

Execution and final integration verification are pending.

## Project Structure

```text
AtmoSync/
|
|-- main.py
|-- sensor_readings.csv
|-- requirements.txt
|-- README.md
|-- PROJECT_STATUS.md
|-- WEEK4_IMPLEMENTATION.md
|-- OPTIMIZATION.md
|-- run_atmosync.ps1
|
|-- kafka/
|   |-- producer.py
|   |-- consumer.py
|   |-- consumer_backup_before_snowflake.py
|
|-- frontend/
|   |-- app.py
|   |-- assets/
|
|-- scripts/
|   |-- validate_sensor_data.py
|
|-- atmosync_dbt/
|   |-- dbt_project.yml
|   |-- seeds/
|   |-- models/
|
|-- logs/
```

## Assumptions and Limitations

- Sensor readings are simulated; no physical IoT sensors are connected.
- Market prices and financial inputs use prototype/mock data.
- Risk thresholds and spoilage percentages are prototype assumptions.
- Risk classification is not a scientifically validated food-safety prediction.
- Complete Kafka-to-Snowflake ingestion is not yet verified.
- External Slack and Email notifications are not implemented.
- The Streamlit dashboard is the current visualization interface.
- Apache Superset deployment is deferred.

## Pending Core Work

- Complete Kafka-to-Snowflake integration.
- Complete dbt and Snowflake integration.
- Finalize dashboard data integration.
- Update project documentation after development.
- Perform complete end-to-end testing after development is finished.

## Future Enhancements

- Physical IoT sensor integration.
- Automated scheduled pipeline execution.
- Slack and Email notifications.
- Snowflake performance benchmarking.
- Apache Superset deployment.
- Live agricultural market-price integration.

## Documentation

- [Project Architecture](project_architecture.md)
- [Data Sources](data_sources.md)
- [Project Status](PROJECT_STATUS.md)
- [Week 4 Implementation](WEEK4_IMPLEMENTATION.md)
- [Optimization](OPTIMIZATION.md)

## Project Information

**Project:** AtmoSync - Micro-Climate Arbitrage Analytics

**Developer:** Shweta Jathar

**Repository:** [AtmoSync on GitHub](https://github.com/jatharshweta/AtmoSync-MicroClimate-Analytics-)

---

*AtmoSync is an academic analytics prototype. Its simulated readings and financial recommendations are intended for demonstration and learning purposes.*
