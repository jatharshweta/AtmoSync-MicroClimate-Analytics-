# AtmoSync - Data Sources and Dataset Documentation

## 1. Project Overview

AtmoSync uses synthetic sensor data, agricultural market-price reference information, and industrial sensor datasets to develop a micro-climate monitoring and analytics prototype.

The project uses Python for sensor simulation, Apache Kafka for event streaming, Snowflake for data storage, dbt for transformations, and Streamlit for dashboard visualization.

Data is classified into:
- Synthetic prototype data
- External reference datasets
- Mock market-price data

## 2. Synthetic Sensor Dataset

**File:** `sensor_readings.csv`
**Source:** Generated using the AtmoSync Python simulator.

**Columns:**
- timestamp
- container_id
- temperature_c
- humidity_percent
- vibration_mm_s
- sensor_status

**Simulation configuration:**
- Containers: 2
- Container IDs: CONT_001 and CONT_002
- The simulator generates sample sensor readings for both containers.

**Purpose:**
- Simulate transportation sensor readings.
- Demonstrate sensor-data validation.
- Provide sample events for Kafka streaming.
- Support Snowflake storage and dbt transformations.
- Power container monitoring and analytics in the dashboard.

**Limitation:**

The readings are synthetic. They do not represent measurements from physical transportation containers or live IoT sensors.

## 3. Agricultural Market Price Reference Dataset - Kaggle

**File:** `daily_price.csv`
**Source:** [Agricultural Commodity Prices in India - Kaggle](https://www.kaggle.com/code/arvindkhoda/price-of-agricultural-commodities-data/input)

**Columns inspected:**
- State
- District
- Market
- Commodity
- Variety
- Grade
- Min Price
- Max Price
- Modal Price

**Previously inspected dataset details:**
- Records: 5,557
- Columns: 9
- States: 23
- Districts: 245
- Markets: 531
- Commodities: 186
- Tomato records: 225
- Arrival Date column: Not available
- Price unit: Not independently verified

**Purpose:**

Reference information for understanding agricultural commodity prices and comparing prices across markets.

**Limitation:**

This reference dataset has not been integrated into the current Snowflake analytics pipeline. Since it does not contain an arrival-date column, it cannot independently support historical price trends or time-series forecasting.

## 4. Tomato Market Price Research - AGMARKNET

**Source:** AGMARKNET / Ministry of Agriculture and Farmers Welfare, Government of India.

**Research selection:**
- Commodity: Tomato
- State: Maharashtra
- District: Kolhapur
- Research period: 1 October 2026 - 16 November 2026

**Previously inspected research details:**
- Portal displayed 74 matching records.
- 10 records were visible in the inspected result.
- Sample modal price values included 1000, 800, and 900.
- Price units and complete metadata require verification.
- Full dataset download was not completed.

**Purpose:**

Explore dated tomato market-price information for future market comparisons.

**Limitation:**

This is preliminary research. The complete dataset has not been downloaded or integrated into Snowflake. The sample values must not be treated as verified current market prices.

## 5. Industrial Fault Detection Dataset

**File:** `industrial_fault_detection_data_1000.csv`
**Source:** [Industrial IoT Fault Detection - Kaggle](https://www.kaggle.com/code/amandaillona/shapelet-propo/input)

**Columns inspected:**
- Timestamp
- Vibration (mm/s)
- Temperature (°C)
- Pressure (bar)
- RMS Vibration
- Mean Temp
- Fault Label

**Previously inspected details:**
- Records: 1,000
- Columns: 7
- Time interval: One minute between records
- Fault Label 0: 609 records
- Fault Label 1: 303 records
- Fault Label 2: 88 records
- Missing values: None observed during inspection

**Purpose:**

Reference for understanding industrial sensor readings, vibration analysis, and fault-detection concepts.

**Limitation:**

This dataset represents industrial machinery, not refrigerated transportation containers. Its fault labels are not treated as verified food-spoilage labels.

## 6. Sensor Fault Detection Dataset

**File:** `sensor-fault-detection.csv`
**Source:** [Sensor Fault Detection Data - Kaggle](https://www.kaggle.com/code/kerneler/starter-sensor-fault-detection-data-5681d09f-8/input)

**Columns inspected:**
- Timestamp
- SensorId
- Value

**Previously inspected details:**
- Records: 62,629
- Columns: 3
- Separator: Semicolon (;)
- Sensor ID: 1
- Date range: 1 August 2016 - 1 September 2017
- Sensor description: PT100 temperature sensor in an industrial environment

**Purpose:**

Reference for timestamp-based sensor readings and sensor-event analysis.

**Limitation:**

The source describes an industrial PT100 sensor. Its readings are not assumed to represent refrigerated-container conditions.

## 7. AtmoSync Mock Market Price Seed

**File:** `market_prices.csv`
**Location:** `atmosync_dbt/seeds/market_prices.csv`
**Source:** Synthetic mock reference data prepared for the project prototype.

**Sample market information:**

| Market | Commodity | Price per kg | Distance (km) |
|---|---|---:|---:|
| Kolhapur Market | Tomato | 30 | 40 |
| Pune Market | Tomato | 42 | 230 |
| Mumbai Market | Tomato | 50 | 375 |
| Sangli Market | Tomato | 35 | 50 |

**Purpose:**
- Demonstrate market-wise price comparisons.
- Join market information with container analytics.
- Prepare exploratory market recommendation outputs.

**Limitation:**

These are mock demonstration values, not verified current agricultural market prices. The price and distance assumptions should not be used for actual trading or transportation decisions.

## 8. Container Route Dataset

**File:** `container_routes.csv`
**Location:** `atmosync_dbt/seeds/container_routes.csv`
**Source:** Synthetic route data created for the project prototype.

**Columns:**
- container_id
- origin
- destination
- departure_timestamp
- arrival_timestamp
- distance_km

**Purpose:**
- Analyze sample route records.
- Calculate travel duration.
- Prepare route-based analytics.
- Demonstrate container route recommendations.

**Limitation:**

The route records are synthetic. They do not represent verified GPS tracking or actual transportation journeys.

## 9. Dataset Selection and Usage

| Dataset | Purpose | Current Status |
|---|---|---|
| Synthetic Sensor Data | Container monitoring | Generated by simulator |
| Kaggle Market Prices | Commodity price reference | Previously inspected |
| AGMARKNET Tomato Prices | Dated market-price research | Preliminary research |
| Industrial Fault Detection | Fault-analysis reference | Previously inspected |
| Sensor Fault Detection | Sensor-event reference | Previously inspected |
| Mock Market Prices | Market comparison prototype | Prepared as dbt seed |
| Container Routes | Route analysis prototype | Prepared as dbt seed |

## 10. Data Quality and Verification

The project includes the following data-quality and pipeline components:

- Synthetic sensor data is generated using the Python simulator.
- `scripts/validate_sensor_data.py` checks missing values, duplicate readings, invalid numeric values, and sensor-range errors.
- The validation script generates a data-quality report.
- Kafka Producer is designed to monitor newly appended sensor CSV readings and publish them to the `sensor_readings` topic.
- Kafka Consumer contains Snowflake ingestion logic with message validation and offset handling.
- Snowflake RAW storage is configured for sensor readings.
- dbt models and seed files are included for transformations and analytics.
- Streamlit dashboard presents sensor monitoring, data quality information, and market intelligence.
- Kafka-to-Snowflake end-to-end ingestion has not yet been verified.
- Final dbt/Snowflake integration and complete pipeline testing remain pending.

Historical test counts and record counts are not presented as current results because they have not been reverified against the latest project state.

## 11. Pending Data Requirements

1. Complete and verify dated tomato market-price data.
2. Verify market-price units and source metadata.
3. Integrate verified market-price records into Snowflake.
4. Validate market-wise price comparison logic.
5. Verify dataset licensing before redistribution.
6. Identify additional validated cold-chain sensor datasets.
7. Complete and verify Kafka-to-Snowflake ingestion.
8. Complete final integration of dbt models and dashboard data.

## 12. Research Status

Initial reference dataset inspection has been documented.

The project uses synthetic sensor readings and mock market-price and route data for prototype development. External industrial datasets are retained as reference material and are not treated as validated cold-chain datasets.

The current development focus is completing the Kafka-to-Snowflake pipeline, finalizing dbt/Snowflake integration, connecting the dashboard to the completed pipeline, and performing end-to-end testing after development is complete.

The project clearly distinguishes between simulated data, external reference datasets, preliminary market research, and verified data.

---

**Project:** AtmoSync - Micro-Climate Arbitrage Analytics
**Developer:** Shweta Jathar
**Repository:** [AtmoSync on GitHub](https://github.com/jatharshweta/AtmoSync-MicroClimate-Analytics-)
