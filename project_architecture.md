# AtmoSync - Micro-Climate Arbitrage Analytics

## 1. Project Overview

AtmoSync is an IoT data streaming and analytics prototype designed to monitor simulated micro-climate conditions during the transportation of perishable agricultural products.

The project combines Python sensor simulation, Apache Kafka event streaming, Snowflake cloud data warehousing, dbt data transformation, SQL analytics and Streamlit dashboard visualization.

The system explores how sensor readings and agricultural market reference data can support container monitoring, spoilage-risk analysis and market-based recommendations.

## 2. Project Objectives

- Simulate sensor readings for transportation containers.
- Monitor temperature, humidity and vibration.
- Stream sensor events using Apache Kafka.
- Store sensor data in Snowflake.
- Transform raw data using dbt.
- Perform container-level analytics.
- Analyze temperature and route information.
- Calculate prototype spoilage risk scores.
- Estimate arbitrage margins and transportation costs.
- Generate container monitoring and rerouting recommendations.
- Visualize analytical results through a dashboard.

## 3. Technology Stack

| Technology | Responsibility |
|---|---|
| Python | Sensor simulation and data processing |
| Apache Kafka | Sensor event streaming |
| Docker | Kafka container deployment |
| Snowflake | Cloud data warehouse |
| dbt Core | SQL-based data transformation |
| SQL | Data querying and analytics |
| Streamlit | Analytics dashboard |
| Plotly | Interactive visualizations |
| CSV | Sensor data and seed datasets |
| Git and GitHub | Version control and documentation |

## 4. System Architecture

AtmoSync currently has two connected development workflows: sensor event streaming and data warehousing/analytics.

### 4.1 Sensor Simulation and Streaming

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
(Integration Verification Pending)
```

The Python simulator generates synthetic sensor readings and stores them in CSV format.

The Kafka Producer monitors newly appended CSV records and publishes them as JSON messages to the `sensor_readings` topic.

The Kafka Consumer receives these messages and contains Snowflake ingestion logic.

**Current limitation:** Complete Kafka-to-Snowflake ingestion has not yet been verified end to end.

### 4.2 Data Warehousing and Analytics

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
Snowflake Analytics Data
        |
        v
Streamlit Dashboard
```

Sensor data has been loaded into Snowflake through CSV upload.

dbt staging and analytical models transform the raw data into analytics-ready datasets.

The Streamlit dashboard provides visual monitoring and analytical summaries.

### 4.3 Market and Route Analytics

```text
Market Prices CSV
        |
        v
dbt Seeds
        |
        |
Container Routes CSV
        |
        v
dbt Models
        |
        v
Market and Route Analytics
```

Market prices and route information use prototype datasets. They are not verified live market prices or actual transportation records.

## 5. Component Description

### 5.1 Python IoT Simulator

The Python simulator generates synthetic readings for two transportation containers.

The generated sensor parameters include:

- Temperature
- Humidity
- Vibration
- Timestamp
- Container ID
- Sensor status

The generated readings are stored in `sensor_readings.csv`.

Configured prototype ranges:

| Parameter | Prototype Range |
|---|---|
| Temperature | 2–8 °C |
| Humidity | 80–95% |
| Vibration | 0.1–0.8 mm/s |

These are configurable prototype assumptions, not scientifically validated food-safety or transportation standards.

### 5.2 Apache Kafka

Apache Kafka is used as the event-streaming layer.

Main components:

- Topic: `sensor_readings`
- Producer: Reads newly appended sensor records from CSV and publishes JSON messages.
- Consumer: Receives Kafka messages and contains Snowflake insertion logic.

The Producer and Consumer source code have been developed.

The Producer includes input validation, delivery acknowledgement and retry configuration.

The Consumer includes Snowflake connection configuration, message validation and duplicate-prevention logic.

**Current status:** Final broker operation and Kafka-to-Snowflake end-to-end integration verification are pending.

### 5.3 Snowflake Data Warehouse

Snowflake is used as the cloud data warehouse.

Configured database objects:

- Database: `ATMOSYNC_DB`
- Raw Schema: `RAW`
- Raw Table: `SENSOR_READINGS`
- Analytics Schema: `ANALYTICS`
- Stage: `ATMOSYNC_CSV_STAGE`

The sensor table uses the following fields:

- `TIMESTAMP`
- `CONTAINER_ID`
- `TEMPERATURE_C`
- `HUMIDITY_PERCENT`
- `VIBRATION_MM_S`
- `SENSOR_STATUS`

The existing raw sensor data has been loaded through CSV upload.

Automatic ingestion through the Kafka Consumer remains pending final verification.

### 5.4 dbt Core

dbt Core with the Snowflake adapter is used for SQL-based data transformation and analytics.

Important models include:

**A. `stg_sensor_readings`**

- Reads raw sensor data.
- Cleans container identifiers.
- Converts sensor values into numeric types.
- Identifies missing or invalid values.
- Classifies prototype sensor conditions.

**B. `container_analytics`**

- Calculates container-level metrics.
- Aggregates sensor readings.
- Provides temperature, humidity and vibration summaries.
- Uses market reference information.

**C. `spoilage_arbitrage`**

- Calculates temperature risk.
- Calculates humidity risk.
- Calculates vibration risk.
- Calculates exposure risk.
- Combines risk factors.
- Classifies containers into LOW, MEDIUM, HIGH and CRITICAL categories.
- Calculates estimated revenue, costs, spoilage loss and net margin.
- Prepares exploratory recommendations.

**D. `container_routes_analysis`**

- Uses synthetic route information.
- Analyzes route details and transportation duration.

**E. `temperature_analysis`**

- Analyzes temperature readings.
- Prepares temperature-based analytical summaries.

Additional alert and analytics models are included in the project.

The project also contains dbt seed datasets:

- `market_prices.csv`
- `container_routes.csv`

**Note:** dbt models and data quality tests have been configured. Final integrated execution and verification remain pending.

### 5.5 Advanced Analytics

The project includes the following prototype analytical features:

- Temperature risk score
- Humidity risk score
- Vibration risk score
- Exposure risk score
- Combined spoilage risk score
- Risk classification
- Estimated purchase cost
- Estimated transportation cost
- Estimated spoilage loss
- Net arbitrage margin
- Container rerouting recommendations

Prototype financial assumptions:

- Purchase cost per kg: 20
- Transportation cost per kg per km: 0.05
- Example cargo weight: 100 kg

Risk thresholds and financial values are illustrative assumptions, not verified market or food-safety standards.

### 5.6 Streamlit Dashboard

Streamlit is the current dashboard interface.

The dashboard contains three main sections:

**A. Overview & Analytics**
- Project analytics overview
- Sensor data summary
- Data quality summary
- Analytical indicators

**B. Container Monitoring**
- Container-wise sensor monitoring
- Temperature, humidity and vibration indicators
- Sensor-wise alert summaries
- Container recommendations

**C. Market Intelligence**
- Market reference information
- Container-level analytical results
- Risk and profitability information

The dashboard uses Plotly for interactive visualizations.

Final integration with the complete Kafka and Snowflake data pipeline remains pending.

### 5.7 Sensor Data Validation

The validation script is located at:

`scripts/validate_sensor_data.py`

It checks:

- Required CSV columns
- Missing values
- Invalid numeric values
- Duplicate records
- Sensor range errors
- Sensor-wise invalid values

It also generates a validation report under the `logs/` directory.

### 5.8 Pipeline Automation

The PowerShell pipeline script is:

`run_atmosync.ps1`

It is configured to:

1. Start the pipeline.
2. Validate sensor data.
3. Stop execution if validation fails.
4. Run `dbt build` after successful validation.
5. Generate timestamp-based log files.
6. Handle execution errors.

The script is currently designed for manual execution. Scheduled automation is a future enhancement.

## 6. Data Sources

The project uses the following data categories:

1. **Synthetic sensor data:** Generated by the Python simulator.
2. **Mock market-price data:** Used for prototype market analysis.
3. **Synthetic route data:** Used for container route analysis.
4. **External reference datasets:** May be used for future market and sensor research.

Mock datasets are not treated as verified live agricultural market prices or real transportation telemetry.

Refer to `data_sources.md` for additional details.

## 7. Data Flow

### 7.1 Sensor Streaming Workflow

1. Python simulator generates sensor readings.
2. Readings are stored in CSV format.
3. Kafka Producer monitors newly appended rows.
4. Producer publishes JSON messages to Kafka.
5. Kafka Consumer receives the messages.
6. Consumer is configured to insert readings into Snowflake.
7. Final end-to-end integration verification remains pending.

### 7.2 Data Warehousing Workflow

1. Sensor CSV data is uploaded to Snowflake RAW.
2. dbt staging models clean and classify the readings.
3. dbt analytics models calculate container-level metrics.
4. Market-price and route seeds provide prototype reference data.
5. Analytics models prepare data for dashboard visualization.

### 7.3 Dashboard Workflow

1. Streamlit loads available analytical data.
2. Sensor and container metrics are prepared.
3. Plotly visualizations display analytical results.
4. Monitoring and market intelligence sections display summaries and recommendations.

## 8. Current Implementation Status

| Component | Status |
|---|---|
| Python sensor simulator | Developed |
| Synthetic CSV generation | Implemented |
| Sensor validation script | Developed |
| Kafka Producer | Code updated |
| Kafka Consumer | Code updated |
| Kafka-to-Snowflake integration | Pending verification |
| Snowflake RAW database objects | Configured |
| dbt staging models | Developed |
| dbt analytics models | Developed |
| dbt quality tests | Configured |
| Spoilage risk analysis | Developed |
| Net arbitrage margin calculation | Developed |
| Rerouting recommendations | Developed |
| Streamlit dashboard | Developed |
| Dashboard data quality summary | Developed |
| PowerShell pipeline script | Updated |
| Final integrated pipeline | Pending |
| End-to-end testing | Pending |

## 9. Assumptions and Limitations

- Sensor readings are simulated prototype data.
- No physical IoT sensors are connected.
- Sensor thresholds are configurable prototype assumptions.
- Risk scores are not scientifically validated spoilage predictions.
- Market prices and financial inputs use mock data.
- Rerouting recommendations are exploratory.
- Kafka-to-Snowflake integration is not yet verified end to end.
- Final dashboard integration remains pending.
- External Slack and Email notifications are not implemented.
- Scheduled pipeline execution is not configured.
- Apache Superset deployment is deferred; Streamlit is the current dashboard.

## 10. Future Scope

- Integrate physical IoT sensors.
- Complete automated Kafka-to-Snowflake ingestion.
- Integrate verified agricultural market-price data.
- Improve spoilage-risk analytics using validated datasets.
- Configure scheduled pipeline execution.
- Implement Slack and Email notifications.
- Perform Snowflake performance benchmarking.
- Explore Apache Superset deployment.
- Complete end-to-end testing.

## 11. Expected Outcome

AtmoSync demonstrates an academic data engineering and analytics prototype combining simulated sensor data, event streaming, cloud data warehousing, SQL transformations and interactive visualization.

The project aims to demonstrate how container monitoring, prototype spoilage-risk analysis and market reference information can support transportation analytics.

---

**Project:** AtmoSync - Micro-Climate Arbitrage Analytics

**Developer:** Shweta Jathar

**Repository:** [AtmoSync on GitHub](https://github.com/jatharshweta/AtmoSync-MicroClimate-Analytics-)
